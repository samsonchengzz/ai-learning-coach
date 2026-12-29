# AI 高效学习 · AI Learning Coach

[中文使用指南](#中文)　|　[English guide](#english)

一个可以陪你做题的 Codex 项目。先自己试，卡住时要一点提示，再换一道题，看看自己能不能独立完成。

A study coach for Codex. Try a problem, get one hint when you need it, then test yourself on a fresh example.

## 中文

### 第一次使用

你需要一台电脑和能打开**本地项目文件夹**的 Codex 客户端。第一次用可以看 [OpenAI 入门指南](https://developers.openai.com/codex/quickstart/)。登录后按下面的步骤操作。日常学习不用写代码，也不用单独安装三个助教。

1. **下载。** 在 GitHub 仓库首页点 **Code → Download ZIP**。如果已经拿到 ZIP，直接从下一步开始。
2. **解压。** Windows 用户右键选“全部解压”，Mac 用户双击压缩包。把解压后的文件夹放在方便找回的位置，例如“文稿”。保留整个文件夹。
3. **打开项目。** 在 Codex 中选择打开本地文件夹。选中**直接包含 `AGENTS.md` 和 `README.md` 的那一层**。如果里面还有一层同名文件夹，点进去确认。隐藏的 `.agents` 和 `.codex` 要保留。遇到项目信任提示，先核对来源和内容，确认可信再授权。
4. **在这个项目里新建聊天。** 复制下面这句发给教练。无需上传课件。

```text
我想学统计学。请用中文带我开始，一次只问我一个问题。
```

**怎样知道打开对了？** 第一次学习时，你应该会看到类似这样的开场。

> **第1阶段｜了解背景**
>
> 这次学习最接近哪种情况？
>
> 跟着学校课程学 · 准备考试 · 自己学新知识 · 解决实际问题 · 还没想好

选一个最接近的答案，或直接打字。如果没有可点击的按钮，回复字母或文字就行。跟学校课程学时，教练会分开确认教学大纲、指定教材和手头的资料。没有资料就说“先用你的例子”。

### 跟着试一题

不知道该怎么描述自己卡在哪里？把下面这段直接发给教练。

```text
甲班有 10 人，平均 80 分。乙班有 30 人，平均 90 分。
我算的是 (80 + 90) ÷ 2 = 85。先别告诉我答案，只给一个提示。
```

1. 根据提示，自己重新列式，把思路发回去。
2. 做通后说 **“换一个不同场景的题，考同一个知识点，这次不要提示。”**
3. 结束时说 **“今天到这里，帮我总结并保存进度。”**
4. 下次打开同一个项目，说 **“继续学统计学。”** 有到期题就先复习，否则接着上次的任务练。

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
- **网页与聊天有什么区别？** 聊天模考需要说“交卷”。要自动计时收卷，可以要求制作互动页。网页进度留在使用它的浏览器里。要让教练分析网页成绩，请导出进度并发到聊天。网页的字体和公式显示可能需要联网。

### 常见问题

| 遇到的情况 | 解决办法 |
| --- | --- |
| 教练直接长篇讲课，没有阶段或问题 | 确认打开了正确的文件夹，然后发“请读取项目根目录的 AGENTS.md 和主动学习 Skill，按教学流程一次问我一题。” |
| 只有 README，看不到助教 | 重新下载并完整解压。只复制可见文件容易漏掉隐藏目录。直接打开本地项目，在了解来源后检查[项目信任设置](https://developers.openai.com/codex/config-basic/)。 |
| 没有 Python 或存不下进度 | 自动记录和复习页构建需要 Python 3.9 或以上。可先说“请用 Markdown 记录这次学习”。目录不能写入时，让教练给一份可复制的续学记录。 |
| 换了电脑或找不到上次进度 | 先确认当前目录里有原来的 `学习进度.md`。新下载的 ZIP 是空白副本。把旧文件备份后再恢复，已有同名文件时先核对。 |

[查看英文指南 ↓](#english) · [项目文件与测试](#project-files)

## English

### Start your first lesson

Use a computer with a Codex client that can open a **local project folder**. If you are new to Codex, follow the [OpenAI quickstart](https://developers.openai.com/codex/quickstart/) and sign in. You can start a lesson without typing commands or installing individual tutors.

1. **Download the project.** On the GitHub repository page, select **Code → Download ZIP**. If you already have the ZIP file, skip this step.
2. **Extract the ZIP.** On Windows, right-click it and choose **Extract All**. On a Mac, double-click it. Keep the extracted folder somewhere you can find it again, such as Documents.
3. **Open the folder in Codex.** Select the folder that **directly contains both `AGENTS.md` and `README.md`**. If you see only another folder, go one level deeper. Keep the hidden `.agents` and `.codex` directories. If asked to trust the project, review its contents and source first.
4. **Start a new chat inside that project.** Paste this message. You can try it without any course materials.

```text
I want to learn statistics. Coach me in English and ask me one question at a time.
```

**How do I know it worked?** A first session should start with something like this.

> **Stage 1 · Getting started**
>
> What best describes why you are studying this?
>
> Following a class · Preparing for an exam · Learning on my own · Solving a practical problem · Not sure yet

Choose an option or type your own reply. If the buttons are unavailable, reply with a letter or a few words. For a school course, the coach checks the syllabus, assigned textbook and available materials one at a time. If you have none, say “Use your own example.”

### Try one problem

Paste this to practice asking for help without giving up the chance to solve the problem yourself.

```text
Class A has 10 students and an average score of 80. Class B has 30 students
and an average of 90. I got (80 + 90) ÷ 2 = 85 for the combined average.
Give me one hint without telling me the answer.
```

1. Try the calculation again and send your reasoning.
2. Once you have solved it, say **“Test the same idea in a different setting. No hints this time.”**
3. To finish, say **“Stop for today. Summarize my work and save my progress.”**
4. Next time, open the same project and say **“Continue with statistics.”** The coach starts with a review if one is due. Otherwise, it picks up where you left off.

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
- **What about the interactive page?** Say “Submit” to hand in a chat exam. Request an interactive page for automatic timed submission. Page progress stays in the browser you used. Export it and share the report in the chat for feedback. Fonts and equation rendering may need an internet connection.

### Troubleshooting

| Problem | Try this |
| --- | --- |
| I got a long lecture with no stage or question | Check the folder, then say “Read AGENTS.md at the project root and follow the active-learning-coach skill. Ask one question at a time in English.” |
| I only see the README or the specialists are missing | Download and extract the whole ZIP again. Copying only visible files can leave out hidden directories. Check [project trust settings](https://developers.openai.com/codex/config-basic/) after reviewing the source. |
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

互动复习页使用 Ruoshi Zhang 的 [study-guide](https://github.com/rzhang569/study-guide)，保留其 [MIT 许可](.agents/skills/active-learning-coach/vendor/study-guide/LICENSE)。可选的 PDF 样卷结构统计脚本另需 `pypdf`。

The interactive review page uses Ruoshi Zhang’s [study-guide](https://github.com/rzhang569/study-guide) under its [MIT license](.agents/skills/active-learning-coach/vendor/study-guide/LICENSE). Only the optional PDF exam structure tool requires `pypdf`.
