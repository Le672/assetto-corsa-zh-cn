# Assetto Corsa 简体中文精校工具

面向 Steam 原版《Assetto Corsa》（App 244210），不是 Assetto Corsa Competizione、Content Manager 或 Custom Shaders Patch 的语言包。

本仓库只提供自行编写的本地构建脚本、术语表和测试。它不包含游戏程序、原版语言文件、贴图、字体、车型资料原文、任何个人存档或运行日志。请在自己的正版安装目录上运行。构建步骤不上传本机游戏文件。

## 本地构建

使用 Python 3.11 或更高版本，进入本目录：

    python -B -m unittest -v test_ac_builder test_ac_install
    python -B ac_builder.py --source "路径\assettocorsa"
    python -B add_tooltips.py .
    python -B ac_install.py preview --game "路径\assettocorsa"

预检通过后，退出原版启动器和赛道程序，再运行：

    python -B ac_install.py install --game "路径\assettocorsa"

在原版启动器的「选项 → 常规 → 界面语言」选择简体中文。记录安装时显示的备份编号，必要时还原：

    python -B ac_install.py rollback --game "路径\assettocorsa" --backup 备份编号

本地构建结果、覆盖清单和备份不应提交到 GitHub。Steam 更新或第三方补丁修改资源后，工具会拒绝覆盖。

## 设计与范围

构建时加入 5 个原版展厅、7 种原版天气和自定义锦标赛的漏翻标签。只翻译简中显示，不改展厅 ID、天气配置或其他语言。

简中启动器使用系统字体「微软雅黑 UI」及安全的中文字体回退，不重分发字体。字典按赛车语境区分差速器预载、前轴制动力分配、高速压缩阻尼、前束和外倾；品牌、车型代号、数值、配置键及物理数据不改。原版游戏实际使用的赛中字体不由启动器样式控制。

车型扩展工具只替换资料的说明字段。使用者需提供自己的已审校中文说明与检查结果；请参考 bio_stage.py --help。完整的游戏资料和翻译副本不会随工具分发。

非 Kunos 官方产品。Assetto Corsa 等名称归相关权利人所有。