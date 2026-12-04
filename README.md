# TeleStream Bot — Categorized Build Cache (`dev` Branch)

This single `dev` branch stores all rolling 5-version Windows build caches organized by build category folder (auto-split into `<= 90 MiB` volumes whenever an archive exceeds `95 MiB`):

| Folder | Category | Contents | Retention |
| :--- | :--- | :--- | :---: |
| `tdlib-msvc-obj/` | TDLib MSVC Build Objects | `td_src/build` incremental MSVC `.obj`/`.lib`/CMake cache (`7z` split `<= 90 MiB`) | Last 5 versions |
| `app-win64-build/` | Native Win64 App Build | `tsb-cpp-.exe`, `app_icon.o`, `tdjson.dll`, OpenSSL/zlib DLLs, `WebView2Loader.dll`, verification evidence | Last 5 versions |
| `index/` | Master Catalog | Auto-updated catalog of all build-cache categories and latest versions | Live |
