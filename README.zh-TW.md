# Mergeline

<p align="center">
  <img src="docs/media/feature.jpg" alt="Mergeline：第三方 GitLab® 行動用戶端" width="640">
</p>

**把 GitLab® 放進口袋。** Mergeline 是以手機為主的 GitLab 用戶端，支援 GitLab.com 和自架 GitLab：議題、合併請求的審查與合併、CI/CD pipeline 和日誌、檔案、收件匣，另外還有**自備金鑰的 AI 助理**，可以解釋程式碼、提出修改，每一筆寫入都由你確認。

[English](README.md) · **繁體中文**

[安裝](#安裝) · [功能](#功能) · [需求](#需求) · [隱私與安全](#隱私與安全) · [從原始碼建置](#從原始碼建置) · [參與貢獻](#參與貢獻)

> **專案主場：** https://gitlab.com/aa22396584/gitlab-mobile 。議題、合併請求和發行版都在那裡。GitHub 上的儲存庫是 `main` 的唯讀鏡像。

<p align="center">
  <img src="docs/media/demo-ai.gif" alt="AI 助理解釋檔案、提出留言，經同意後寫入（Demo 模式）" width="640">
</p>

## 安裝

| 管道 | 價格 | Android 套件名稱 | 更新方式 |
|---|---|---|---|
| [Google Play](https://play.google.com/store/apps/details?id=app.mergeline) | US$3.99 | `app.mergeline` | 由 Google Play 更新 |
| [GitLab 發行頁](https://gitlab.com/aa22396584/gitlab-mobile/-/releases)（APK） | 免費 | `io.gitlabmobile.gitlab_mobile` | 在 app 裡：**我的 › 應用程式更新**（下載的檔案先核對 SHA-256，才開啟安裝程式） |

- 兩個管道都由這個儲存庫建置。套件名稱和簽章金鑰不同，所以無法互相更新。
- **不用帳號就能試：** 在登入畫面點 **試用 Demo**。Demo 模式用的是內建的範例資料。
- **先看影片：** 示範影片有[英文](https://www.youtube.com/watch?v=ikrNOT5f__I)和[繁體中文](https://www.youtube.com/watch?v=oXaaAxL1h_E)。
- iOS 版還沒發行。

<details>
<summary>驗證從 GitLab 管道下載的檔案</summary>

每個 GitLab 發行版都附上 APK、`SHA256SUMS` 和 `build-metadata.json`（原始碼 commit、版本、pipeline、簽章憑證）。

```sh
sha256sum --ignore-missing -c SHA256SUMS
apksigner verify --print-certs gitlab-mobile-<commit>-release.apk
```

GitLab 管道的發行 APK 都由同一個固定的 CI 身分簽章，憑證 SHA-256 是：

```text
5bec28281b4c1405f9ee47590c40665a24b0f984fc0d6b8854a3458e8db0a71d
```

指紋不同，就表示檔案不是這個專案的發行 pipeline 產生的。細節見 [CI › Android signing lanes](docs/CI.md#android-signing-lanes)。從 Google Play 安裝的版本由 Google Play 簽章和驗證。

</details>

## 畫面截圖

| GitLab 隨手可得 | 審查程式碼 | 核准並合併 | CI/CD 一眼看完 |
|---|---|---|---|
| <img src="docs/media/screenshot-1-home.jpg" width="160" alt="首頁"> | <img src="docs/media/screenshot-2-review.jpg" width="160" alt="合併請求的 diff 和討論"> | <img src="docs/media/screenshot-3-merge.jpg" width="160" alt="合併請求摘要，含核准與合併"> | <img src="docs/media/screenshot-4-ci.jpg" width="160" alt="Pipeline 的工作"> |

| 整個專案 | AI 提議，你決定 | 寫入後再讀回確認 |
|---|---|---|
| <img src="docs/media/screenshot-5-project.jpg" width="160" alt="專案總覽"> | <img src="docs/media/screenshot-6-ai-confirm.jpg" width="160" alt="AI 確認卡"> | <img src="docs/media/screenshot-7-ai-done.jpg" width="160" alt="AI 寫入後經讀回確認"> |

截圖和影片都是 **Demo 模式**的範例資料。

## 功能

- **用手機做事：** 專案、檔案和 Markdown（圖片，點一下才載入的音訊和影片）、議題和工作項目、合併請求（diff、行內討論、核准、合併）、pipeline 的工作和即時日誌、發行版、標籤、里程碑、程式碼片段、wiki 等等。
- **收件匣：** 待辦、審查請求、提及和指派，滑一下就標成完成。
- **AI 助理（自備金鑰）：** 支援 OpenAI 相容的 Chat Completions、OpenAI Responses 和 Anthropic Messages。助理會讀你正在看的頁面，需要時再讀同一個專案的其他內容；app 自己能做的寫入，它都能提議。
  - 每一筆寫入都先出現**確認卡**；高風險的寫入要你輸入名稱；每筆寫入之後都會讀回確認。
  - 資料離開裝置前，機密會先遮蔽；敏感檔案不會送出。
  - 可以在 app 裡回報 AI 的回答（回答下方的**回報**）。
- **帳號和隱私：** GitLab.com 和 HTTPS 的自架站台、多個帳號、用 PAT 登入、app 鎖、加密的草稿，以及可選的加密 AI 對話紀錄。沒有開發者伺服器、沒有分析追蹤、沒有廣告，見[隱私權政策](docs/PRIVACY.md#mergeline-隱私權政策)。
- **離線閱讀：** 加密的讀取快取和離線專案副本。
- **24 種語言**、淺色和深色外觀、動態色彩、大字體。

## 需求

- **Android 7.0（API 24）以上。**
- **GitLab 18.11 以上**，GitLab.com 或用 HTTPS 連線的自架站台都可以。較舊的站台盡量維持可讀，但部分畫面會顯示 `unsupported` 而不載入。工作項目留言的寫入（包含 AI 協助的寫入）需要 GitLab 18.9 以上，最低版本已經涵蓋。有一個例外：工作項目開發列的「關閉用合併請求」數量需要 GitLab 19.4，低於這個版本會顯示為無法取得。
- **登入：** 個人存取權杖（PAT）。建立和編輯需要 `api` 範圍；只讀的話 `read_api` 就夠。專案角色和站台政策照樣適用。
- **自架站台用公司 CA 或自簽憑證：** 登入因為憑證不受信任而被拒時，app 會提供**匯入此站台的 CA 憑證**。你確認指紋之後，這張憑證只對那一個站台生效。
- **AI 助理（可選）：** 你自己的 API 金鑰，端點可以是 OpenAI 相容、OpenAI Responses 或 Anthropic Messages。在支援的 Android 手機上也可以改用內建的裝置端模型；它能解釋和摘要，但不會寫入。

## 隱私與安全

- **沒有開發者伺服器、沒有分析追蹤、沒有廣告。** App 只連到你加入的 GitLab 站台，以及你自己設定的 AI 供應商（有設定的話）。
- **憑證**留在平台的安全儲存區。每個 API 用戶端只綁定一個帳號，拒絕非預期的 API 目標，而且不會帶著憑證跟隨轉址。
- **AI 用的是你自己的金鑰。** 你接受某個供應商的同意畫面之前，不會有任何資料送給它。資料離開裝置前機密會先遮蔽，敏感檔案不會送出，每一筆寫入都要你確認，寫入後還會讀回。
- **加密存在裝置上的資料：** 編輯器草稿、讀取快取、你儲存的離線專案副本，以及你開啟後的 AI 對話紀錄。登出會清除該帳號的快取。

完整內容見[隱私權政策](docs/PRIVACY.md#mergeline-隱私權政策)和[安全說明](SECURITY.md)（英文），後者也說明怎麼回報漏洞。

## Mergeline 不是什麼

- 不是 GitLab 官方 app，見[聲明](#聲明)。
- 不是 WebView 包裝：畫面是 Flutter 寫的，直接呼叫 GitLab 的 REST 和 GraphQL API。
- 不是代管服務：沒有 Mergeline 帳號，你和你的 GitLab 之間也沒有後端。
- 不附 AI 訂閱：雲端助理用的是你自己帶來的金鑰和供應商。

## 從原始碼建置

Flutter 透過 `.fvmrc` 固定在 **3.47.2**（Dart 3.13.2），`pubspec.lock` 有提交並強制使用。

```sh
fvm flutter pub get --enforce-lockfile
fvm flutter analyze --no-pub
fvm flutter test --no-pub
python3 tool/bootstrap.py --flutter .fvm/flutter_sdk/bin/flutter   # 產生 android/ 和 ios/，這兩個目錄不在版本控制裡
fvm flutter build apk --debug --flavor gitlab
```

建置 Android 版還需要 [Android local signing](docs/ANDROID_SIGNING.md) 說明的本機簽章身分。完整的環境設定、Python 端檢查、CI、截圖、啟動圖示和實機 smoke 工具，都在[開發指南](docs/DEVELOPMENT.md)（英文）。

## 文件

以下文件除了隱私權政策以外都是英文。

- [變更紀錄](CHANGELOG.md)：每個版本改了什麼。
- [計畫與狀態](docs/PLAN_STATUS.md)：正在做什麼、順序，以及每一塊的進度。
- [架構總覽](docs/ARCHITECTURE.md)：一頁看完程式碼的地圖。
- [開發指南](docs/DEVELOPMENT.md)：建置、測試、CI 和發行的做法。
- [文件索引](docs/README.md)：其他所有文件，包含隱私、商店頁面、簽章、驗證台帳和稽核。

## 參與貢獻

歡迎在 [GitLab](https://gitlab.com/aa22396584/gitlab-mobile) 回報問題、提出功能需求和送合併請求。請先讀 [CONTRIBUTING.md](CONTRIBUTING.md)。安全問題請照 [SECURITY.md](SECURITY.md) 的方式私下回報，不要開公開議題。

## 支持

這個專案如果幫你省了時間，可以[請我喝杯咖啡](https://buymeacoffee.com/iml1s)。

## 授權

GNU Affero General Public License v3.0（AGPL-3.0）。Copyright (C) 2026 ImL1s。見 [LICENSE](LICENSE)。

## 聲明

Mergeline 是獨立的第三方軟體，與 GitLab Inc. 沒有關聯，也未經 GitLab Inc. 背書、贊助或核准。

Mergeline is independent third-party software. It is not affiliated, endorsed, sponsored, or approved with or by GitLab Inc.

GITLAB is a trademark of GitLab Inc. in the United States and other countries and regions.
