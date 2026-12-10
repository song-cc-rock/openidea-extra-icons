# Extra Icons for OpenIDEA

为 OpenIDEA 提供 Extra Icons 开源版风格的文件和文件夹图标，保留原始 SVG 图形、浅色与深色变体，默认显示尺寸为 **16 像素**。

这是独立社区移植，与 JetBrains、Extra Icons 原作者及 OpenIDEA 官方没有隶属关系。文件和文件夹图标来自仍以 MIT 许可发布的[固定开源快照](https://github.com/sksar/intellij-extra-icons/tree/db74001c49d45832f4caefe5cf96ac29079c797f)，并非当前商业版本的完整复刻。

插件标题图标 `icon.svg` 根据 [Icons8](https://icons8.com/) 的 [Class Dojo 图标](https://icons8.com/icon/gneoY7Y6v3Sw/class-dojo) 100×100 PNG 描摹为 SVG，属第三方素材，适用独立的[素材使用条款](https://icons.docs.icons8.com/)。

## 安装与使用

从本仓库 [Releases](https://github.com/song-cc-rock/openidea-extra-icons/releases) 下载 `.oiplugin`，在 OpenIDEA 的 **设置 › 插件 › 齿轮菜单 › 从插件包文件安装** 中选择该文件。

安装后在 **设置 › 插件 › Extra Icons** 中应用主题，也可在 **设置 › 外观与行为 › 外观 › 文件图标主题** 中选择。主题设置页可调整图标尺寸（默认 16 像素），也可通过「显示文件图标」和「显示文件夹图标」控制可见性，两项默认开启。这些选项按主题保存，应用设置后在使用相应主题时生效。

**0.4.2 需要 OpenIDEA v0.1.58 或更新的兼容版本（插件 API 1.21）。** 旧版 OpenIDEA 请继续使用 [0.2.0](https://github.com/song-cc-rock/openidea-extra-icons/releases/tag/v0.2.0)（API 1.2 起）或 [0.1.0](https://github.com/song-cc-rock/openidea-extra-icons/releases/tag/v0.1.0)（API 1.0 起）。

排除目录现在也会尝试匹配文件夹名称规则，例如被标记为排除目录的 `node_modules` 会显示 Extra Icons 图标。默认显示文件夹图标时，没有匹配规则的排除目录会回退到宿主排除目录图标（`folder-excluded`）。关闭 Extra Icons 的文件夹图标后，源码根目录和模块仍使用宿主图标。插件只包含清单、映射、图标和文档，**没有 WASM、激活程序或权限申请**。

## 移植范围

包含 **387 条映射**（340 条文件、47 条文件夹）和 **419 个 SVG**。迁移开源快照中可用文件名、扩展名、路径和直接父目录表达的规则，保持上游的先后顺序。规则不区分大小写；深色主题自动使用可用的 `_dark.svg`，标记为新 UI 的资源采用上游的新 UI 版本。

依赖 JetBrains 项目上下文、文件内容、Git 状态、工作区根目录判断、项目 facet 或内部 IDE 图标 ID 的规则不迁移；另外跳过两条 JetBrains 异常类兼容规则和一条原本无法命中的正则，共跳过 64 条源规则。备选图标选择器、商业版本新增资源和其他 JetBrains 专属功能不在本次移植范围内。转换时会逐项输出跳过原因。

Docker、Docker Compose、Docker Ignore 的默认资源超过宿主单个 SVG 的 64 KiB 限制，改用上游自带的备选 SVG；HTTP 文件的默认 PNG 也改用其 SVG 备选资源。具体文件与许可证见 NOTICE.md。

## 检查与打包

本地检查只使用 Python 3.11 标准库：

```sh
python scripts/check_theme.py
```

按 [OpenIDEA 官方文档](https://openidea.sh/zh/plugins/guides/icon-themes)安装 `openidea-plugin`，然后检查并打包：

```sh
openidea-plugin check .
openidea-plugin pack . --key /安全目录/song-cc-rock.key --publisher song-cc-rock --out ../song-cc-rock.extra-icons-0.4.2.oiplugin
openidea-plugin check ../song-cc-rock.extra-icons-0.4.2.oiplugin
```

升级版本时沿用已登记的发布者密钥，**不要重新生成密钥，也不要提交或上传私钥**。以上示例中的密钥路径请换成本机路径。GitHub Actions 使用 OpenIDEA v0.1.58 官方工具检查源目录及打包结果，但不代替发布签名。

用 `plugin.toml` 中 `change-notes-file` 指向的 Markdown 作为对应版本的 GitHub Release 正文。把签名后的安装包上传到该 Release，并核对上传文件的 SHA-256（PowerShell 可用 `Get-FileHash -Algorithm SHA256 ../song-cc-rock.extra-icons-0.4.2.oiplugin`）。随后在 [OpenIDEA 社区插件登记仓库](https://github.com/l0ng-ai/openidea-plugins) 的 `plugins/song-cc-rock.extra-icons.toml` 追加新版本、安装包下载链接和哈希，保留旧版本条目。

## 更新图标资源

转换器只接受固定提交，避免引入后续已改变许可的资源：

```sh
git clone https://github.com/sksar/intellij-extra-icons.git ../extra-icons-reference
git -C ../extra-icons-reference checkout db74001c49d45832f4caefe5cf96ac29079c797f
python scripts/import_icons.py ../extra-icons-reference
python scripts/check_theme.py
```

重新生成后还需运行官方 `openidea-plugin check .`。SVG 中的样式表转换为内联样式，以满足宿主的 SVG 净化规则。

## 许可证

移植代码采用 MIT。上游图标的 MIT 版权声明、个别 SVG 自带的 Apache 2.0 声明及许可证全文保留在 [NOTICE.md](NOTICE.md) 和对应 SVG 中；`NOTICE.md` 会随安装包分发。
