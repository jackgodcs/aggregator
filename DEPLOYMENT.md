# 定时订阅更新

- GitHub Actions 每天 UTC 18:18（北京时间次日 02:18）检查日期，以北京时间 2026-12-06 为基准每三天执行一次 Collect，跨月不重置；其他日期仅运行日期检查，跳过抓取。手动触发不受日期限制。调度可能延迟，并非精确定时服务。
- 仅启用 Collect，停用其余上游工作流，避免额外自动执行。
- `GIST_LINK`：`用户名/Gist ID`；输出到 Secret Gist。知道链接的人仍然可以访问。
- `GIST_PAT`：仅授予 Gists 读写权限的个人访问令牌，必须保存在 Actions Secrets，不得提交到仓库。
- `BRINGYOUR_JWT`：单个 BringYour 账户的访问令牌，仅保存在 Actions Secrets。
- BringYour 复用同一个账户和 Gist 缓存的设备凭据；暂时无法连接时保留缓存，不自动增建设备。遇到配额或鉴权错误，不自动重新注册或更换出口规避限制。
- BringYour 输出缓存为 `bringyour.json`，同时合并进上游格式转换流程。各客户端对 SOCKS5 的支持不同；以输出的 Clash 配置为准。
- 不承诺节点永久有效、住宅 IP 属性或特定风险评分；不上传本机 Clash 配置、历史节点和个人文件。
- GitHub 的长期不活跃仓库可能暂停定时工作流，令牌到期也需人工更新。定期检查 Actions 的实际运行记录。
