// Verify model readiness, offline pipe mode, and UTF-16 paths on Windows 7.
// Report a failed initialization to the caller before accepting any images.
#include "logging.h"
#include "ocr_engine.h"

#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <string>
#include <cstring>
#include <thread>
#include <mutex>
#include <atomic>
#include <condition_variable>
#include <algorithm>
#include <filesystem>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#pragma comment(lib, "ws2_32.lib")
#else
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <fcntl.h>
#endif

#include <opencv2/core.hpp>
#include <opencv2/imgproc.hpp>
#include <opencv2/imgcodecs.hpp>
#include "3rdparty/json/json.hpp"

using json = nlohmann::json;

enum class RunMode
{
    CLI,
    PIPE,
    TCP
};

struct AppConfig
{
    RunMode mode = RunMode::CLI;
    std::string config_path;
    std::string model_path;
    int tcp_port = 18043;
    bool verbose = false;
    bool use_vulkan = false;
};

AppConfig g_config;
std::unique_ptr<OCR::OCREngine> g_ocr_engine;
std::mutex g_engine_mutex;
std::atomic<bool> g_running{true};

namespace
{

#ifdef _WIN32
// Convert UTF-8 string to wide string (for Windows Unicode path support)
static std::wstring utf8_to_wide(const std::string &utf8_str)
{
    if (utf8_str.empty()) return std::wstring();
    int size = MultiByteToWideChar(CP_UTF8, 0, utf8_str.c_str(), -1, nullptr, 0);
    if (size <= 0) return std::wstring();
    std::wstring wide(size - 1, 0);
    MultiByteToWideChar(CP_UTF8, 0, utf8_str.c_str(), -1, &wide[0], size);
    return wide;
}
#endif

std::string base64_decode(const std::string &input)
{
    static const char table[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string output;
    output.reserve(input.size() * 3 / 4);

    std::vector<int> T(256, -1);
    for (int i = 0; i < 64; i++)
        T[table[i]] = i;

    int val = 0, bits = 0;
    for (unsigned char c : input)
    {
        if (T[c] == -1 && c != '=')
            continue;
        val = (val << 6) | T[c];
        bits += 6;
        if (bits >= 8)
        {
            output.push_back(static_cast<char>((val >> (bits - 8)) & 0xFF));
            bits -= 8;
        }
    }
    return output;
}

bool load_config(const std::string &config_path, json &config)
{
    std::ifstream file(config_path);
    if (!file.is_open())
    {
        std::cerr << "Failed to open config file: " << config_path << std::endl;
        return false;
    }

    try
    {
        file >> config;
        return true;
    }
    catch (const json::parse_error &e)
    {
        std::cerr << "JSON parse error: " << e.what() << std::endl;
        return false;
    }
}

cv::Mat load_image_from_json(const json &input)
{
    cv::Mat image;

    if (input.contains("img_base64"))
    {
        std::string base64_str = input["img_base64"];
        std::string decoded = base64_decode(base64_str);
        std::vector<uchar> data(decoded.begin(), decoded.end());
        image = cv::imdecode(data, cv::IMREAD_COLOR);
    }
    else if (input.contains("img_bytes"))
    {
        if (input["img_bytes"].is_array())
        {
            std::vector<uchar> data = input["img_bytes"].get<std::vector<uchar>>();
            image = cv::imdecode(data, cv::IMREAD_COLOR);
        }
    }
    else if (input.contains("img_path"))
    {
        std::string path = input["img_path"];
#ifdef _WIN32
        // cv::imread on Windows uses the local code page (e.g. GBK) to interpret
        // paths, but the path from JSON is UTF-8 encoded. When the path contains
        // non-ASCII characters (e.g. Chinese), cv::imread fails to find the file.
        // Workaround: read file bytes with a wide-character path, then use cv::imdecode.
        std::wstring wide_path = utf8_to_wide(path);
        std::ifstream file(std::filesystem::path(wide_path), std::ios::binary);
        if (file.is_open())
        {
            std::vector<uchar> data((std::istreambuf_iterator<char>(file)),
                                     std::istreambuf_iterator<char>());
            image = cv::imdecode(data, cv::IMREAD_COLOR);
        }
#else
        image = cv::imread(path, cv::IMREAD_COLOR);
#endif
    }

    return image;
}

json create_success_response(const std::vector<OCR::OCRResult> &results)
{
    json response;
    response["code"] = 200;
    response["data"] = json::array();

    for (const auto &result : results)
    {
        json item;
        item["score"] = result.line.scores.empty() ? 0.0f : result.line.scores[0];
        item["text"] = result.line.text;

        json box = json::array();
        for (const auto &pt : result.box.points)
        {
            box.push_back({pt.x, pt.y});
        }
        item["box"] = box;

        response["data"].push_back(item);
    }

    if (results.empty())
    {
        response["code"] = 300;
        response["data"] = json::array();
    }

    return response;
}

json create_error_response(int code, const std::string &error_msg)
{
    json response;
    response["code"] = code;
    response["data"] = json::array();
    response["error"] = error_msg;
    return response;
}

json create_init_response(bool success, const std::string &message)
{
    json response;
    response["code"] = success ? 200 : 400;
    response["data"] = json::array();
    response["message"] = message;
    return response;
}

bool initialize_engine()
{
    std::lock_guard<std::mutex> lock(g_engine_mutex);

    if (g_ocr_engine)
    {
        g_ocr_engine.reset();
    }

    if (g_config.config_path.empty())
    {
        std::cerr << "Config path not specified" << std::endl;
        return false;
    }

    auto engine = std::make_unique<OCR::OCREngine>();
    if (!engine->Initialize(g_config.config_path))
    {
        return false;
    }

    g_ocr_engine = std::move(engine);
    return true;
}

std::string process_request(const json &input)
{
    if (!g_ocr_engine)
    {
        json resp = create_error_response(400, "Engine not initialized");
        return resp.dump();
    }

    cv::Mat image = load_image_from_json(input);

    if (image.empty())
    {
        json resp = create_error_response(400, "Failed to load image");
        return resp.dump();
    }

    try
    {
        std::vector<OCR::OCRResult> results = g_ocr_engine->Run(image);
        json resp = create_success_response(results);
        return resp.dump();
    }
    catch (const std::exception &e)
    {
        json resp = create_error_response(400, std::string("OCR processing failed: ") + e.what());
        return resp.dump();
    }
}

bool set_nonblocking(int fd)
{
#ifdef _WIN32
    u_long mode = 1;
    return ioctlsocket(fd, FIONBIO, &mode) == 0;
#else
    int flags = fcntl(fd, F_GETFL, 0);
    if (flags == -1)
        return false;
    return fcntl(fd, F_SETFL, flags | O_NONBLOCK) == 0;
#endif
}

}

void print_usage(const char *program_name)
{
    std::cout << "Usage: " << program_name << " [OPTIONS]\n\n"
              << "Options:\n"
              << "  -c, --config <path>     Path to config.json (required)\n"
              << "  -m, --mode <mode>       Run mode: cli, pipe, tcp (default: cli)\n"
              << "  -p, --port <port>       TCP port for tcp mode (default: 18043)\n"
              << "  -v, --verbose           Enable verbose output\n"
              << "  --vulkan                Use Vulkan GPU acceleration\n"
              << "  -h, --help              Show this help message\n\n"
              << "Run modes:\n"
              << "  cli   - Command line: " << program_name << " -c config.json image.jpg\n"
              << "  pipe  - Pipe mode:   echo '{\"img_path\":\"test.jpg\"}' | " << program_name << " -m pipe -c config.json\n"
              << "  tcp   - TCP mode:     " << program_name << " -m tcp -c config.json -p 18043\n";
}

bool parse_arguments(int argc, char *argv[])
{
    g_config.mode = RunMode::CLI;

    for (int i = 1; i < argc; i++)
    {
        std::string arg = argv[i];

        if (arg == "-c" || arg == "--config")
        {
            if (i + 1 < argc)
                g_config.config_path = argv[++i];
        }
        else if (arg == "-m" || arg == "--mode")
        {
            if (i + 1 < argc)
            {
                std::string mode = argv[++i];
                if (mode == "cli")
                    g_config.mode = RunMode::CLI;
                else if (mode == "pipe")
                    g_config.mode = RunMode::PIPE;
                else if (mode == "tcp")
                    g_config.mode = RunMode::TCP;
            }
        }
        else if (arg == "-p" || arg == "--port")
        {
            if (i + 1 < argc)
                g_config.tcp_port = std::stoi(argv[++i]);
        }
        else if (arg == "-v" || arg == "--verbose")
        {
            g_config.verbose = true;
        }
        else if (arg == "--vulkan")
        {
            g_config.use_vulkan = true;
        }
        else if (arg == "-h" || arg == "--help")
        {
            print_usage(argv[0]);
            return false;
        }
        else if (arg[0] != '-')
        {
            g_config.model_path = arg;
        }
    }

    return true;
}

int run_cli_mode(const std::string &image_path)
{
    if (!initialize_engine())
    {
        std::cerr << "Failed to initialize OCR engine" << std::endl;
        return 1;
    }

    cv::Mat image;
#ifdef _WIN32
    // Same UTF-8 path issue as load_image_from_json on Windows
    std::wstring wide_path = utf8_to_wide(image_path);
    std::ifstream file(std::filesystem::path(wide_path), std::ios::binary);
    if (file.is_open())
    {
        std::vector<uchar> data((std::istreambuf_iterator<char>(file)),
                                 std::istreambuf_iterator<char>());
        image = cv::imdecode(data, cv::IMREAD_COLOR);
    }
#else
    image = cv::imread(image_path, cv::IMREAD_COLOR);
#endif
    if (image.empty())
    {
        std::cerr << "Failed to load image: " << image_path << std::endl;
        return 1;
    }

    auto results = g_ocr_engine->Run(image);

    for (const auto &res : results)
    {
        std::cout << res.line.text << std::endl;
    }

    return 0;
}

int run_pipe_mode()
{
    if (!initialize_engine())
    {
        std::cerr << "Failed to initialize OCR engine" << std::endl;
        return 1;
    }

    std::cout << "OCR init completed." << std::endl;
    std::string buffer;
    buffer.reserve(8192);

    while (g_running)
    {
        char ch;
        std::cin.read(&ch, 1);

        if (std::cin.eof())
        {
            break;
        }

        if (ch == '\n' || ch == '\r')
        {
            if (!buffer.empty())
            {
                buffer.erase(remove(buffer.begin(), buffer.end(), '\r'), buffer.end());

                if (!buffer.empty())
                {
                    try
                    {
                        auto input = json::parse(buffer);
                        std::string output = process_request(input);
                        std::cout << output << std::endl;
                    }
                    catch (const json::parse_error &e)
                    {
                        json resp = create_error_response(400, std::string("JSON parse error: ") + e.what());
                        std::cout << resp.dump() << std::endl;
                    }
                }
                buffer.clear();
            }
        }
        else
        {
            buffer.push_back(ch);
        }
    }

    return 0;
}

int run_tcp_mode()
{
    if (!initialize_engine())
    {
        std::cerr << "Failed to initialize OCR engine" << std::endl;
        return 1;
    }

#ifdef _WIN32
    WSADATA wsa_data;
    if (WSAStartup(MAKEWORD(2, 2), &wsa_data) != 0)
    {
        std::cerr << "WSAStartup failed" << std::endl;
        return 1;
    }
#endif

#ifdef _WIN32
    SOCKET server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd == INVALID_SOCKET)
#else
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0)
#endif
    {
        std::cerr << "Failed to create socket" << std::endl;
        return 1;
    }

    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, (const char *)&opt, sizeof(opt));

    struct sockaddr_in address;
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(static_cast<unsigned short>(g_config.tcp_port));

    if (bind(server_fd, (struct sockaddr *)&address, sizeof(address)) < 0)
    {
        std::cerr << "Failed to bind to port " << g_config.tcp_port << std::endl;
#ifdef _WIN32
        closesocket(server_fd);
        WSACleanup();
#else
        close(server_fd);
#endif
        return 1;
    }

    if (listen(server_fd, 5) < 0)
    {
        std::cerr << "Failed to listen on port" << std::endl;
#ifdef _WIN32
        closesocket(server_fd);
        WSACleanup();
#else
        close(server_fd);
#endif
        return 1;
    }

    std::cout << "TCP server listening on port " << g_config.tcp_port << std::endl;

    std::vector<std::thread> threads;

    while (g_running)
    {
        struct sockaddr_in client_addr;
        socklen_t client_len = sizeof(client_addr);
#ifdef _WIN32
        SOCKET client_fd = accept(server_fd, (struct sockaddr *)&client_addr, &client_len);
        if (client_fd == INVALID_SOCKET)
#else
        int client_fd = accept(server_fd, (struct sockaddr *)&client_addr, &client_len);
        if (client_fd < 0)
#endif
        {
            if (g_running)
                std::cerr << "Failed to accept connection" << std::endl;
            continue;
        }

#ifdef _WIN32
        threads.emplace_back([client_fd]() {
            u_long mode = 1;
            ioctlsocket(client_fd, FIONBIO, &mode);

            std::string buffer;
            buffer.reserve(4096);

            char recv_buf[4096];
            int retries = 0;
            const int max_retries = 10;

            while (retries < max_retries)
            {
                int bytes = recv(client_fd, recv_buf, sizeof(recv_buf) - 1, 0);
                if (bytes > 0)
                {
                    recv_buf[bytes] = '\0';
                    buffer += recv_buf;

                    try
                    {
                        auto j = json::parse(buffer);
                        std::string output = process_request(j);

                        send(client_fd, output.c_str(), static_cast<int>(output.size()), 0);
                    }
                    catch (const json::parse_error &)
                    {
                        if (!buffer.empty())
                            retries++;
                        else
                            retries = max_retries;
                        std::this_thread::sleep_for(std::chrono::milliseconds(50));
                        continue;
                    }
                    break;
                }
                else if (bytes == 0)
                {
                    break;
                }
                else
                {
                    int err = WSAGetLastError();
                    if (err == WSAEWOULDBLOCK)
                    {
                        retries++;
                        std::this_thread::sleep_for(std::chrono::milliseconds(50));
                        continue;
                    }
                    break;
                }
            }

            closesocket(client_fd);
        });
#else
        threads.emplace_back([client_fd]() {
            int flags = fcntl(client_fd, F_GETFL, 0);
            fcntl(client_fd, F_SETFL, flags | O_NONBLOCK);

            std::string buffer;
            buffer.reserve(4096);

            char recv_buf[4096];
            int retries = 0;
            const int max_retries = 10;

            while (retries < max_retries)
            {
                int bytes = recv(client_fd, recv_buf, sizeof(recv_buf) - 1, 0);
                if (bytes > 0)
                {
                    recv_buf[bytes] = '\0';
                    buffer += recv_buf;

                    try
                    {
                        auto j = json::parse(buffer);
                        std::string output = process_request(j);

                        send(client_fd, output.c_str(), output.size(), 0);
                    }
                    catch (const json::parse_error &)
                    {
                        if (!buffer.empty())
                            retries++;
                        else
                            retries = max_retries;
                        std::this_thread::sleep_for(std::chrono::milliseconds(50));
                        continue;
                    }
                    break;
                }
                else if (bytes == 0)
                {
                    break;
                }
                else
                {
                    if (errno == EAGAIN || errno == EWOULDBLOCK)
                    {
                        retries++;
                        std::this_thread::sleep_for(std::chrono::milliseconds(50));
                        continue;
                    }
                    break;
                }
            }

            close(client_fd);
        });
#endif
    }

    for (auto &t : threads)
    {
        if (t.joinable())
            t.join();
    }

#ifdef _WIN32
    closesocket(server_fd);
    WSACleanup();
#else
    close(server_fd);
#endif

    return 0;
}

int main(int argc, char *argv[])
{
    // Initialize logging (output to stderr to not interfere with JSON responses on stdout)
    // Use warning level to minimize log output during pipe/tcp mode
    static plog::ConsoleAppender<plog::MyFormatter> appender(plog::streamStdErr);
    plog::init(plog::warning, &appender);

    if (!parse_arguments(argc, argv))
        return 0;

    if (g_config.config_path.empty())
    {
        std::cerr << "Error: Config file not specified. Use -c option." << std::endl;
        print_usage(argv[0]);
        return 1;
    }

    if (g_config.verbose)
    {
        std::cout << "Mode: ";
        switch (g_config.mode)
        {
        case RunMode::CLI:
            std::cout << "CLI";
            break;
        case RunMode::PIPE:
            std::cout << "PIPE";
            break;
        case RunMode::TCP:
            std::cout << "TCP";
            break;
        }
        std::cout << std::endl;
        std::cout << "Config: " << g_config.config_path << std::endl;
        std::cout << "Vulkan: " << (g_config.use_vulkan ? "enabled" : "disabled") << std::endl;
    }

    switch (g_config.mode)
    {
    case RunMode::CLI:
        if (g_config.model_path.empty())
        {
            std::cerr << "Error: Image path required for CLI mode" << std::endl;
            return 1;
        }
        return run_cli_mode(g_config.model_path);

    case RunMode::PIPE:
        return run_pipe_mode();

    case RunMode::TCP:
        return run_tcp_mode();
    }

    return 0;
}
