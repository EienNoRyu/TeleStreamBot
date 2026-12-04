# TeleStream Bot — Categorized Build-Cache Sub-Branches (dev/*)

Every built component has its own dedicated rolling 5-version cache sub-branch (auto-split into <= 90 MiB parts when > 95 MiB):

| Sub-Branch | Category | Contents | Retention |
| :--- | :--- | :--- | :---: |
| dev/app-win64-build | Native Win64 App | 	sb-cpp-.exe, pp_icon.o, 	djson.dll, OpenSSL/zlib DLLs, WebView2Loader.dll, verification evidence | Last 5 versions |
| dev/tdlib-msvc-obj | TDLib MSVC Build Objects | 	d_src/build incremental MSVC .obj/.lib/CMake files (split <= 90 MiB 7z volumes) for fast incremental TDLib rebuilds | Last 5 versions |

Last updated by Run #10 ($(v4.44.0) — $verId).
