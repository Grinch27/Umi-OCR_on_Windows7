# Distribution notice review materials (not approved for release)

Binary baseline: Run 47984445823, commit a4c06ba0b695359f355d9c35fd8469ce77646c9c. Preserve the existing three runtime ZIPs and the corresponding-source candidate until actual distribution requirements are settled.

## Reuse without downloading Qt again

The three historical review inputs are Chat-delivered files, not Git-tracked ZIPs. Retain them alongside this directory. Their names and SHA-256 pins are in merge.py. Run Python 3.11+:

```sh
python docs/notice-candidates/merge.py /path/to/retained-inputs docs/notice-candidates/AGPL-3.0.txt win7-distribution-notice-review.zip
```

The merge creates a new ZIP only, with separate qt/, pdfium/, models/ and pymupdf-mupdf/ namespaces, and a per-member SHA-256 manifest. It does not modify runtime or source assets and refuses to overwrite an existing output. It is not called automatically by the production build. On the actual inputs the local test yielded 99 files (96 original members, complete AGPL text, README and manifest), 203277 bytes, SHA-256 d6796add8c77ca99f2dfeea56f9a6fb03964b569a12a9c8ebcb2876d18823bd1. Compression output may vary with zlib versions.

Recovery sources if Chat files are unavailable:

- qt-pdfium-notice-candidate-r15.zip: Run 48013612074 / [Artifact 16146477053](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48013612074/artifacts/16146477053); qt-component-candidates.json, qt-referenced-license-texts.json, qt-attributions.json, pdfium-license.json. Review 72 source entries, 61 provisionally retained and 11 deferred, using the actual runtime modules; see distribution.md. Recover original source texts rather than substitute same-named components.
- pdfium-notice-increment-r16.zip: Run 48017217131 / [Artifact 16147926626](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48017217131/artifacts/16147926626); source-index.json, 45 extracted Qt files and original headers. Keep exact source paths and review conditional GN dependencies.
- model-provenance-candidate-r16.zip: [runtime Artifact 16134013038](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/47984445823/artifacts/16134013038), model input list 16133893835, fixed build workflow and original model cards. Preserve Avafly and PaddleOCR licenses separately; record 21 actual model/dictionary instances and their hashes.

The merge utility requires the exact retained inputs. Reconstructing review inputs from evidence may change their ZIP hashes; review reconstructed content and explicitly update pins rather than silently accepting it. Artifact retention is finite; retain the materials with the binary build records. If both candidates and evidence expire, use the fixed corresponding-source archives and extraction workflows. No guaranteed long-term storage of the three historical ZIPs in Git is claimed.

## PyMuPDF / MuPDF

The upstream [PyMuPDF 1.24.11 COPYING](https://github.com/pymupdf/PyMuPDF/blob/1.24.11/COPYING) and [MuPDF 1.24.10 COPYING](https://github.com/ArtifexSoftware/mupdf/blob/1.24.10/COPYING) are identical Git blob dba13ed2ddf783ee8118c6a581dbf75305f816a3. The full license is preserved verbatim here, not a replacement for copyright and third-party notices.

The actual runtime PyMuPDF dist-info/COPYING has only 18 bytes ("GNU AFFERO GPL 3.0"); no full AGPL text was found in the scan of license/copying/notice-named files. Before distribution include the full license and applicable component notices explicitly, outside Wheel RECORD-managed files. Existing binary ZIPs have not been changed.

Actual runtime pymupdf/_build.py specifies https://mupdf.com/downloads/archive/mupdf-1.24.10-source.tar.gz; the distributed version.h confirms 1.24.10. For all three runtime ZIPs, all 98 hashed RECORD entries and sizes match (99 rows including RECORD itself). The original build pins the official cp38-abi3-win_amd64 Wheel and sdist, and packages the fixed MuPDF source tarball. These support a strong version/source relationship, not a complete historical build attestation.

Upstream build entry points: [setup.py](https://github.com/pymupdf/PyMuPDF/blob/1.24.11/setup.py), [scripts/gh_release.py](https://github.com/pymupdf/PyMuPDF/blob/1.24.11/scripts/gh_release.py), [MuPDF scripts/mupdfwrap.py](https://github.com/ArtifexSoftware/mupdf/blob/1.24.10/scripts/mupdfwrap.py). setup.py supports local MuPDF input and Windows builds, with configurable options. The historical Wheel's exact options and patches and actual source coverage of the combined application still require review. The fixed sdist and MuPDF archive internals have now been inspected as described below. Do not infer a successful reconstruction or exact binary equivalence. No build is required solely to prove a version-level match.

Under AGPLv3 sections 1, 4–6, applicable covered object code distribution requires full license and applicable notices, and complete corresponding source including relevant build/install scripts and modifications. For internet delivery, section 6(d) permits separate equivalent source access at no additional charge, with clear directions and continued availability. Section 13 is an additional obligation for modified covered programs supporting remote network interaction, not a substitute for binary distribution obligations. Determine actual scope of the combined work and applicable license route (AGPL or separately obtained commercial terms) before release. Offline use does not itself waive source obligations.

## Fixed source archive inspection (2026-12-08 UTC)

[Run 48020327669](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48020327669), workflow 445232383, Job 147319522356 success, commit 2dbc07c8763e42eb06dabd725c397870c23031fc. Only the two pinned small upstream archives were downloaded, SHA-256 identical to the binary build inputs; no 833 MB companion download or compilation. [Artifact 16150030947](https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/48020327669/artifacts/16150030947), 218851 bytes, SHA-256 255c6bc802aa6e2c8c2622f2e65f3d8732d0c9eb11d0ff91f000b086fa248502, ZIP integrity checked locally, 29 files.

- PyMuPDF sdist (51199098 bytes): 222 regular files, **no embedded mupdf.tgz**. All 5 requested files present (setup.py, pyproject.toml, pipcl.py, scripts/gh_release.py, COPYING). setup.py, gh_release.py and COPYING blobs match their fixed upstream tags. The build backend is setup, with backend-path ".". Keep the separate MuPDF source archive; it is not redundant.
- MuPDF source (54042778 bytes): 5781 regular files, all 6 requested build/version/license files present, including platform/win32/mupdf.sln and scripts/wrap/__main__.py. COPYING matches PyMuPDF upstream AGPL text. Fourteen nonempty thirdparty directories: curl, extract, freeglut, freetype, gumbo-parser, harfbuzz, jbig2dec, lcms2, leptonica, libjpeg, mujs, openjpeg, tesseract, zlib. Actual selected files include 13 thirdparty license files; this is a targeted sample, not a complete linked-library/font notice list. Member index also identifies additional leptonica and font notices; preserve applicable exact source notices, including nonstandard filenames (e.g. JPEG README and FreeType FTL), without borrowing similarly named Qt/PDFium licenses.
- Actual setup.py build_mupdf_windows prefixes TOFU_CJK_EXT in config.h when overwrite_config is enabled, calls scripts/mupdfwrap.py -d ... -b --devenv ... all, with configurable Tesseract, debug/release, limited API and other flags. Preserve the actual setup.py together with the pinned unmodified source; the script expresses its modification. Default logic is not proof of the historical Wheel's exact invocation. Existing _build.py/RECORD evidence supports the version relationship; do not demand bit-for-bit rebuild solely for this purpose.

The existing companion includes both fixed archives and original binary-build project-source.tar.gz. A complete legal determination still depends on the actual covered-work scope and applicable notices; no source absence or need to recompile was established. No production component changed.

## Future staging

After review and explicit release approval, use the existing source-separated staging logic to add reviewed notice materials under Licenses/ and retain the exact binary-build project source and applicable staging scripts in the companion source archive. Add AGPL-3.0.txt without editing the Wheel RECORD-managed COPYING. Do not insert the entire review bundle as a final notice or claim candidate dependencies are linked. Keep runtime files unchanged and verify only the affected packaging/notice paths. No production workflow changed in round 17.

## External conditions

- Actual Win7 SP1 x64: on the existing three ZIPs, independent writable directories, network disconnected, verify GUI, default 300 DPI OCR of Test/Sample.pdf, search and copy the expected Chinese text, and check original pages and new output. Record CPU/AVX2/F16C/FMA, OS AVX support, DLL-loading API/UCRT prerequisites, display driver/backend, variant, logs and actual results.
- Actual distributor: confirm applicable Microsoft CRT redistribution permission and file/version scope for the 23 bundled instances. Do not provide keys or credentials. If unavailable, assess a separate user-provided CRT route only with approval and real Win7 validation.
- Final notice/source review: complete Qt/PDFium actual applicability, PyMuPDF/MuPDF source and combined-work scope, model conversion provenance and applicable original notices. Preserve independent runtime packages and source availability. No official release until all required conditions are met.

## MuPDF notice increment and retention (2026-12-08 UTC)

The unchanged r17 review ZIP can be supplemented with Chat-delivered `mupdf-notice-increment-r19.zip` (54377 bytes, SHA-256 06ec2511cf1391236f017c78feb3778b0d474705121a05edd4fc1ec248cc56bb). It contains 16 files: exact MuPDF root COPYING and 13 thirdparty license files from Artifact 16150030947, README and notice-index.json. All 14 extracted files match the source evidence byte counts and hashes; root COPYING also matches r17 AGPL. The index records exact source paths and 12 additional existing but unextracted notice paths: thirdparty/leptonica/{leptonica-license.txt,src/leptonica-license.txt}, thirdparty/libjpeg/README, thirdparty/freetype/docs/{FTL.TXT,GPLv2.TXT}, resources/fonts/{droid/NOTICE,han/LICENSE.txt,han/README.txt,noto/COPYING,sil/OFL.txt,sil/README.txt,urw/OFL.txt}. These are review candidates, not an exhaustive notice list or actual linked dependency attestation. Keep the increment beside r17; do not overwrite or repin merge.py. If unavailable, restore the 14 exact texts from mupdf-selected.json and mupdf/ members of Artifact 16150030947. Retrieve remaining applicable texts from the pinned MuPDF 1.24.10 archive. No new source scan or build is necessary for this increment.

### Retain the actual binary-build evidence

GitHub artifact metadata queried on 2026-12-08: all artifacts below are unexpired, with scheduled expiration on 2027-03-08 (UTC). Save locally in an authorized environment before expiration; do not treat Actions retention as durable release source hosting. The repository does not store these binary archives.

| Priority | Run | Artifact | Content |
| --- | --- | --- | --- |
| Essential | 47984445823 | 16134013038 | Exact three source-separated runtime ZIPs; 299268860 bytes |
| Essential | 47984445823 | 16133903235 | Exact companion source candidate; 833237087 bytes |
| Evidence | 47984445823 | 16133803372 | Source staging and Wheel match |
| Evidence | 47984445823 | 16133879104 | GUI launch |
| Evidence | 47984445823 | 16133893835 | Model input inventory |
| Evidence | 47984445823 | 16134017557 | Original package evidence |
| Evidence | 47984445823 | 16134506145 | Engine build evidence |
| Evidence | 47986767199 | 16134427942 | Actual OCR/PDF verification |
| Evidence | 48013612074 | 16146477053 | PE and Qt attribution |
| Evidence | 48017217131 | 16147926626 | PDFium notice sources |
| Evidence | 48020327669 | 16150030947 | PyMuPDF/MuPDF source evidence |
| Optional for unchanged staging procedure | 47984445823 | 16134202124 | Original unseparated candidates |
| Optional for unchanged staging procedure | 47984445823 | 16133962119 | Shared package inputs |
| Optional for build investigation | 47984445823 | 16134273274, 16133718354 | Original engine artifact and engine source inputs |

Also retain the three historical notice inputs, r17 and r19 ZIPs, relevant Run logs and fixed Git commits. Download URLs follow https://github.com/Grinch27/Umi-OCR_on_Windows7/actions/runs/RUN/artifacts/ARTIFACT. Fixed upstream archives can be reacquired only if the URLs remain available and hashes match. Rebuilding may produce different binaries and cannot restore historical actual GUI/OCR results or exact artifact bytes. Preserve actual packages and evidence first. No automatic upload, retention extension, public distribution or release was performed.

### Stop condition

With no new Win7 result, distributor CRT entitlement or concrete defect, do not repeat PE, Qt, MuPDF, OCR or formal build investigations. Final release still requires three-variant real Win7 acceptance, distributor-specific CRT permission, applicable combined-work license/source obligations, model provenance and applicable original notices, and reviewed notice staging with actual packaging scripts. Candidate assets themselves are not evidence of permission to distribute.
