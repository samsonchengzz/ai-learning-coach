# AI 高效学习 · AI Learning Coach

[中文使用指南](#中文)　|　[English guide](#english)

在能读取本地项目的 AI 助手里，用同一套规则学习。先自己试，卡住时要一点提示，再换一道题，看看自己能不能独立完成。

A study coach for AI assistants that can read local project files. Try a problem, get one hint when you need it, then test yourself on a fresh example.

## 中文

### 第一次使用

**已经下载？** 用助手打开直接包含 `AGENTS.md` 的文件夹，在项目聊天里发这一句。

```text
请读取根目录 AGENTS.md，按里面的指引启动学习教练。先问我想学什么，一次只问一题。
```

**还没下载？** 任选一种方式。

- **手动下载** · [下载完整 ZIP](https://github.com/samsonchengzz/ai-learning-coach/archive/refs/heads/main.zip) 或点 GitHub 首页的 **Code → Download ZIP**。Windows 右键“全部解压”，Mac 双击解压。保留隐藏目录 `.agents` 和 `.codex`。如果还有一层同名文件夹，请打开直接放着 `AGENTS.md` 和 `README.md` 的那层。回到上面发送启动语。
- **照视频操作** · 在能联网、下载和写文件的助手中打开一个**新的空文件夹**，一次粘贴下面四行。已有课程和进度时请直接用上面的启动语，别重复下载。

```text
https://github.com/samsonchengzz/ai-learning-coach
请完整下载到当前空目录，保留 .agents 和 .codex。
读取 AGENTS.md 和 active-learning-coach 的 SKILL.md。
启动学习教练，先问我想学什么，每次只问一个问题。
```

### 在哪个工具里打开

| 你的工具 | 操作 |
| --- | --- |
| [Codex](https://developers.openai.com/codex/quickstart/) | 打开本地项目，保留原版三个助教的配置。确认来源可信后再授予项目权限。 |
| [Claude Code](https://code.claude.com/docs/en/memory) | 在解压后的根目录启动。`CLAUDE.md` 只导入 `AGENTS.md`。 |
| [Cursor](https://cursor.com/docs/context/rules) | 打开项目文件夹，在可读取工作区的 Agent 对话里发启动语。 |
| [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) | 把解压后的目录设为本地项目工作目录，在新任务中发启动语。 |
| 其他本地助手 | 允许读取本项目的 Markdown 文件。如果未自动加载规则，使用下面的明确路径。 |

```text
读取 AGENTS.md 和 .agents/skills/active-learning-coach/SKILL.md，启动学习教练，先问我想学什么，一次一题。
```

**可用功能看实际权限。** 能读项目就能按规则带练，无需全局安装。没有子任务时主教练负责全部工作，不用切换工具。没有按钮就回字母或自填。没有 Python 或不能执行命令就用 Markdown 手动续学。目录只读时，结束后复制教练给的续学卡，下次贴回来并说“继续”。不能读取本地项目的普通网页聊天不在这个流程内。

### 跟视频开始第一课

教练问你想学什么时，直接发这句。

```text
我想学 Python 数据分析
```

> **第1阶段｜了解背景**
>
> 你最想先用 Python 做成哪件事？
>
> A. 把数据画成图表　 B. 清理重复行　 C. 合并几张表

点 **“把数据画成图表”**，也可以直接打字。没有数据就说“给我一小组示例数据”。如果先问学习场景，选最符合自己的那项。教练会根据你的回答逐步调整。

- 卡住时说 **“只给我一个提示，剩下的让我自己做。”**
- 画完后说 **“换一组数据，这次让我独立画。”**
- 收尾说 **“今天到这里，帮我保存进度。”** 下次打开原项目说 **“继续学 Python 数据分析。”**

### 你可以直接这样说

| 想做什么 | 发给主教练的话 |
| --- | --- |
| 考前冲刺 | 我明天考试，只剩两小时。请根据我发的考试通知和课件安排复习，讲评时告诉我出处。 |
| 学一项工作技能 | 我会 Excel，今天有 20 分钟。教我用 Python 找出两张表里重复的订单号。 |
| 检查理解 | 我觉得自己懂了。请改一个条件，让我预测结果。 |
| 查找错因 | 比较我最近两次做错的题，帮我验证是不是同一个地方没弄懂。 |
| 模拟考试 | 出一份 5 题小测，一次一题。我说“交卷”后再批改。 |
| 互动复习页 | 用我提供的讲义做中文复习页，先给我看一节样例。 |
| 反过来教 AI | 这次我来教你。你先按我的方法做一个小样，我来检查。 |
| 本次不留档 | 今天只练习，不写入学习进度。 |

发资料可以直接附上文件，也可以把获准使用的资料放进项目内的 `学习素材` 文件夹，再告诉教练文件名和要用的章节。文件夹没有就自己新建。只提供你愿意交给 AI 处理的内容。

### 学习过程中会发生什么

你只和**主教练**聊天。每轮会显示当前阶段，换阶段时说明原因。可以从一道难题直接开始，也可以退回去补基础。

| 阶段 | 你要做的事 |
| --- | --- |
| 1 · 了解背景 | 说清用途、时间和可用资料，确定这次想做到哪一步 |
| 2 · 先试再帮 | 先做一遍，卡住的地方只要一点提示 |
| 3 · 追问理解 | 用自己的话解释关键一步，试着找例外 |
| 4 · 独立考核 | 换新题，拿掉提示自己做 |
| 5 · 复盘错因 | 对照实际作答，确认最先出错的地方，再决定下一步 |

遇到专业任务时，主教练按需委派三个助教，分别核对资料、设计与批改题目、诊断错因。即使看到子任务的活动，也只需回复主教练。当前环境不支持子任务时，主教练会继续带练。角色指令约束了分工，子任务继承当前会话的权限。

### 保存、复习与隐私

- **进度在哪里？** 首次成功保存后，项目里会出现 `学习进度.md`。包含主题、待答题、作答依据、提示和复习日期。可以用文本编辑器查看，手记写在文末“我的笔记”。不要改动自动生成的数据。换电脑请私下复制整个学习文件夹，更新项目前先备份。
- **什么时候复习？** 默认间隔为 1、3、7、14、30 天。到期后轻松独立完成新题，间隔才延长。说“继续”检查各主题，点名课程就只看该课。复习在回来学习时触发，没有定时推送。
- **能共用吗？** 每位学员单独解压一份，使用自己的聊天。相同文件夹中的不同聊天仍共用一份档案。分享时请发原仓库链接或未使用的 ZIP。不要上传已经学过的文件夹、私人课件或成绩。
- **网页与聊天有什么区别？** 聊天模考需要说“交卷”。有 Python 和写入权限时，可以要求制作自动计时的互动页。网页进度留在使用它的浏览器里。要让教练分析网页成绩，请导出进度并发到聊天。网页的字体和公式显示可能需要联网。

### 常见问题

| 遇到的情况 | 解决办法 |
| --- | --- |
| 教练直接长篇讲课，没有阶段或问题 | 确认打开了正确的文件夹，然后发“请读取项目根目录的 AGENTS.md 和主动学习 Skill，按教学流程一次问我一题。” |
| 只有 README，看不到助教 | 重新下载并完整解压。只复制可见文件容易漏掉隐藏目录。如果使用 Codex，在了解来源后检查[项目信任设置](https://developers.openai.com/codex/config-basic/)。 |
| 没有 Python 或存不下进度 | 自动记录和复习页构建需要 Python 3.9 或以上。可先说“请用 Markdown 记录这次学习”。目录不能写入时，让教练给一份可复制的续学记录。 |
| 换了电脑或找不到上次进度 | 先确认当前目录里有原来的 `学习进度.md`。新下载的 ZIP 是空白副本。把旧文件备份后再恢复，已有同名文件时先核对。 |

[查看英文指南 ↓](#english) · [项目文件与测试](#project-files)

## English

### Start your first lesson

**Already downloaded the project?** Open the folder that directly contains `AGENTS.md` and send this in the project chat.

```text
Read AGENTS.md at the project root and follow its instructions to start the coach in English. Ask what I want to learn first, one question at a time.
```

**Need the files?** Choose one option.

- **Download manually.** [Download the complete ZIP](https://github.com/samsonchengzz/ai-learning-coach/archive/refs/heads/main.zip) or choose **Code → Download ZIP** on GitHub. Right-click and select **Extract All** on Windows, or double-click on a Mac. Keep the hidden `.agents` and `.codex` folders. Open the folder containing both `AGENTS.md` and `README.md`, then send the message above.
- **Ask your assistant to download it.** Open a **new, empty folder** in an assistant with network and file access and paste all four lines below. If you already have lessons or progress, use the startup message above instead.

```text
https://github.com/samsonchengzz/ai-learning-coach
Download the full project into this empty folder, including .agents and .codex.
Read AGENTS.md and .agents/skills/active-learning-coach/SKILL.md.
Start the coach in English. Ask what I want to learn first, one question at a time.
```

### Where to open it

| Tool | What to do |
| --- | --- |
| [Codex](https://developers.openai.com/codex/quickstart/) | Open a local project. Keep the three specialist configurations. Review the source before trusting the project. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Start in the extracted project root. The one-line `CLAUDE.md` imports `AGENTS.md`. |
| [Cursor](https://cursor.com/docs/context/rules) | Open the folder and send the startup message in an Agent chat with workspace access. |
| [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) | Set the extracted folder as your local project directory and send the startup message in a new task. |
| Other local assistants | Allow access to the project’s Markdown files. Use the explicit paths below if rules do not load. |

```text
Read AGENTS.md and .agents/skills/active-learning-coach/SKILL.md. Start the coach in English. Ask what I want to learn first, one question at a time.
```

**Features depend on permissions.** No global installation is required. Without delegation, the main coach covers all roles. Without buttons, reply by letter or type your own answer. Without Python or command access, the coach can keep Markdown notes. In a read-only project, copy the handoff at the end and paste it next time with “Continue”. This workflow needs an assistant that can read local files.

### Follow the video for your first lesson

When the coach asks what you want to learn, send this.

```text
I want to learn data analysis with Python.
```

> **Stage 1 · Getting started**
>
> What would you like to do first with Python?
>
> A. Turn data into a chart　 B. Remove duplicate rows　 C. Combine tables

Choose **“Turn data into a chart”** or type your goal. If you have no data, ask for a small sample dataset. If the coach asks about your situation first, choose the closest option. The next question depends on your reply.

- Stuck? Say **“Give me one hint and let me do the rest.”**
- Once the chart works, say **“Give me a new dataset so I can make another chart on my own.”**
- Finish with **“Stop for today and save my progress.”** Next time, open the same project and say **“Continue with Python data analysis.”**

### Messages you can copy

| What you want | What to say |
| --- | --- |
| Prepare for an exam | My exam is tomorrow. I have two hours. Build a plan from the attached exam notice and slides. Cite the source when you give feedback. |
| Learn a work skill | I know Excel. Teach me to find duplicate order IDs across two tables using Python. I have 20 minutes. |
| Check your understanding | Change one condition and let me predict what happens. |
| Find a recurring mistake | Compare my last two mistakes and test whether they have the same cause. |
| Take a mock exam | Give me five questions, one at a time. Wait until I say “Submit” before grading. |
| Make a study page | Build an interactive review page in English from my notes. Show me one section first. |
| Teach the coach | I’ll teach you my method. Make one example and let me check it. |
| Skip saving | Do not write this session to my progress file. |

Attach materials directly, or create a folder named `materials` inside the project and tell the coach which file and chapters to use. Only share content you are allowed and willing to have the AI process.

### How a session works

Talk to the **main coach** throughout. It labels the current stage and explains each change. You can start with a problem you are already working on or go back to a prerequisite.

| Stage | Your part |
| --- | --- |
| 1 · Getting started | Share your goal, time and materials. Decide what success looks like. |
| 2 · Guided practice | Try the task first. Ask for a small hint where you get stuck. |
| 3 · Explain your reasoning | Explain a key step in your own words or find an exception. |
| 4 · Independent check | Solve a new problem without hints. |
| 5 · Review mistakes | Use your work to locate the first error and choose what to practice next. |

The coach can delegate to three specialists for source checks, assessment design and grading, and analysis of mistakes. You may see their activity. Reply only to the main coach. Where delegation is unavailable, the coach handles the task directly. The specialists inherit the session’s permissions and follow instructions that limit their roles.

### Progress, review and privacy

- **Where is my progress?** After the first successful save, look for `学习进度.md` (“Learning progress”) in the project folder. It stores your topics, unfinished questions, evidence from answers, hints and review dates. Keep this filename unchanged. You can add personal notes under `我的笔记` at the end. Leave the generated sections intact. Back up the folder privately before updating or changing computers.
- **When do I review?** The default intervals are 1, 3, 7, 14 and 30 days. An easy, independent answer to a new question at a scheduled review extends the interval. “Continue” checks all topics. Name a topic to stay within it. The coach checks when you return and sends no background reminders.
- **Can learners share a folder?** Give each person a fresh copy and their own chat. Chats in the same folder share one progress file. Share the original repository link or unused ZIP. Keep personal study folders, scores and course materials out of public repositories.
- **What about the interactive page?** Say “Submit” to hand in a chat exam. With Python and write access, request an interactive page for automatic timed submission. Page progress stays in the browser you used. Export it and share the report in the chat for feedback. Fonts and equation rendering may need an internet connection.

### Troubleshooting

| Problem | Try this |
| --- | --- |
| I got a long lecture with no stage or question | Check the folder, then say “Read AGENTS.md at the project root and follow the active-learning-coach skill. Ask one question at a time in English.” |
| I only see the README or the specialists are missing | Download and extract the whole ZIP again. Copying only visible files can leave out hidden directories. In Codex, check [project trust settings](https://developers.openai.com/codex/config-basic/) after reviewing the source. |
| I have no Python or saving failed | Automatic progress tracking and the study page builder use Python 3.9 or newer. Ask for Markdown notes if Python is unavailable. If the folder is read-only, ask for a short handoff you can copy. |
| My previous session is missing | Look for the original `学习进度.md` in the folder you opened. A new ZIP starts empty. Back up existing files before restoring anything. |

[返回中文指南 ↑](#中文) · [Project files](#project-files)

## Project files

| File | 中文 | English |
| --- | --- | --- |
| [AGENTS.md](AGENTS.md) | 主教练入口 | Main coach instructions |
| [SKILL.md](.agents/skills/active-learning-coach/SKILL.md) | 教学流程 | Teaching workflow |
| [team.md](.agents/skills/active-learning-coach/references/team.md) · [agents](.codex/agents) | 分工与角色 | Delegation and roles |
| [intake.md](.agents/skills/active-learning-coach/references/intake.md) · [exam.md](.agents/skills/active-learning-coach/references/exam.md) | 新手访谈与备考 | Intake and exams |
| [progress.md](.agents/skills/active-learning-coach/references/progress.md) | 进度规则 | Progress format |
| [tests](tests) | 隔离测试 | Isolated tests |

内部指令和存档字段主要用中文。可以直接用英文学习。开发者可在项目根目录运行下列测试，普通学习无需执行。

Internal instructions and storage keys are primarily in Chinese. You can study in English. The following command is for developers testing a local copy. Python 3.11+ runs the full suite, including the TOML check.

```sh
python3 -B -m unittest discover -s tests
```

发布空白副本 / Build a clean ZIP · `python3 -B tools/package.py` → `dist/ai-learning-coach.zip`

互动复习页使用 Ruoshi Zhang 的 [study-guide](https://github.com/rzhang569/study-guide)，保留其 [MIT 许可](.agents/skills/active-learning-coach/vendor/study-guide/LICENSE)。可选的 PDF 样卷结构统计脚本另需 `pypdf`。

The interactive review page uses Ruoshi Zhang’s [study-guide](https://github.com/rzhang569/study-guide) under its [MIT license](.agents/skills/active-learning-coach/vendor/study-guide/LICENSE). Only the optional PDF exam structure tool requires `pypdf`.
