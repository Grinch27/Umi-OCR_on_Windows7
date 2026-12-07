#ifndef UTILS_H
#define UTILS_H

#include <opencv2/core.hpp>
#include <opencv2/imgproc.hpp>
#include <opencv2/imgcodecs.hpp>
#include <vector>
#include <string>

#ifdef ENABLE_VULKAN
#include "ncnn_vulkan.h"
#endif

namespace OCR
{

int GetThreads(const int threads);

int GetPreferredGpuDevice();

std::vector<cv::Point2f> GetMinBoxes(const cv::RotatedRect &rrect, int &max_side_len);

float BoxScoreFast(const std::vector<cv::Point2f> &boxes, const cv::Mat &binary);

float GetUnclipDistance(const std::vector<cv::Point2f> &boxes, const float unclip_ratio);

cv::RotatedRect Unclip(const std::vector<cv::Point2f> &boxes, const float unclip_ratio);

cv::Mat GetRotatedCropImage(const cv::Mat &image, std::vector<cv::Point> points);

void Trim(std::string &s);

}   // namespace OCR

#endif // UTILS_H
