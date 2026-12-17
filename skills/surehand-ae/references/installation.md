# 安装与验证

请从发行方取得支持当前版本的工具包。使用 PowerShell 运行 scripts/Install-AE.ps1，显式传入 -Kit 指向已解压的安装包，-Library 指向包含相关 Skill 的目录。已有 Skill 时使用 -McpOnly。先探测当前桌面会话，核对应用和工程，再做只读连接验证。遇到授权请求交给本机用户决定，失败时保留已有配置。
