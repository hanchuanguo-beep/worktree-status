# Worktree Status · 工作树状态

[![tests](https://github.com/hanchuanguo-beep/worktree-status/actions/workflows/test.yml/badge.svg)](https://github.com/hanchuanguo-beep/worktree-status/actions/workflows/test.yml)

一条命令列出一个 Git 仓库的所有工作树（`git worktree`）：它们在哪个目录、哪个分支、有没有没提交的改动。同时开好几个分支并行干活时，用来确认哪里还有东西没收尾。

只用 Python 标准库，需要本机装有 Git。需要 Python 3.9 或更新版本。

## 用法

```sh
python3 branch_board.py                 # 当前目录所在的仓库
python3 branch_board.py ~/code/my-site  # 指定仓库
```

输出示例（示例数据）：

```text
工作树状态 · 3 个工作树
  main  [干净]
    '/Users/me/code/my-site'
  post/new-article  [有改动]
    '/Users/me/code/my-site-post'
  1a2b3c4d (detached)  [干净]
    '/Users/me/code/my-site-review'
```

## 状态说明

| 状态 | 含义 |
|---|---|
| 干净 | 没有未提交的改动 |
| 有改动 | 有修改、新增或删除的文件还没提交 |
| 裸仓库 | 没有工作目录的仓库 |
| 可清理 | 工作树目录已不存在，可以用 `git worktree prune` 清掉 |
| 无法读取 | 目录存在但读取状态失败 |

不在 Git 仓库里运行、目录不存在或没装 Git 时，会给出中文提示并以状态码 1 退出。

## 测试

```sh
python3 -m unittest discover -s tests -v
```

每次推送都会自动运行测试：Python 3.13 在 Linux 和 macOS 上，最低支持的 Python 3.9 在 macOS 上。

独立实现。以 [MIT 许可证](LICENSE) 开源。
