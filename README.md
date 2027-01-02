# Miragea AI配音 · 文字转语音 · 声音克隆 · 字幕生成 Agent Skills & MCP Servers

**AI Voiceover · Text to Speech (TTS) · Voice Cloning · Subtitle Generator — open-source Agent Skills (`SKILL.md`) powered by the official [Miragea](https://miragea.ai) API.**

开源 Agent 技能合集（SKILL.md 格式）：一份文字稿，一条命令生成 **AI配音 WAV + 带时间轴的 SRT 字幕 + 逐句时间 manifest.json**。音色用 Miragea 账号里的角色（可用本人或已获授权的 3–60 秒录音创建私有角色，即声音克隆）；已有的视频或音频也能自动识别生成 SRT / TXT / JSON 字幕。所有技能都随附 Miragea 官方客户端 `miragea_audio.py`，本地只需 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等任何能运行 Python 的 Agent。

Script in, multi-voice voiceover WAV + timed SRT subtitles + per-line timing JSON out. Use roles in your Miragea account (create a private role from your own 3–60 s recording to clone your voice), and turn existing video/audio into SRT, TXT or JSON subtitles. Every skill ships the official Miragea client (`miragea_audio.py`) and needs only the Python 3.9+ standard library — no GPU. Works with Claude Code, Codex, OpenClaw, Cursor, WorkBuddy and any agent that can run Python.

## 技能列表 · Skills

| 技能 Skill | English | 适用场景 · Use case | 路径 Path |
|---|---|---|---|
| [AI配音｜视频配音·声音克隆·字幕生成](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/miragea-video-voiceover) | AI Voiceover for Videos · Voice Cloning · Subtitles | 通用视频配音：口播稿、解说稿、小说推文、广告脚本 · General multi-voice video voiceover | `skills/miragea-video-voiceover` |
| [口播配音｜口播视频·声音克隆·AI配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/koubo-ai-voiceover) | Talking-Head Voiceover · Voice Cloning · Subtitles | 知识/财经/情感口播，竖屏字幕 · Talking-head videos, vertical subtitles | `skills/koubo-ai-voiceover` |
| [电影解说配音｜短剧解说·影视解说·AI配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/movie-recap-ai-voiceover) | Movie Recap Voiceover · Multi-Voice · Subtitles | 电影、短剧解说，旁白与角色分音色 · Movie & drama recaps | `skills/movie-recap-ai-voiceover` |
| [文字转语音｜文本转语音·语音合成·TTS](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/text-to-speech-voiceover) | Text to Speech (TTS) · Speech Synthesis | 文字或整篇文稿转语音（mp3 / wav） · Text or long documents to speech | `skills/text-to-speech-voiceover` |
| [声音克隆｜克隆声音·声音复刻·AI配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-cloning-voiceover) | Voice Cloning Voiceover · Clone Your Voice | 用本人参考音频克隆声音配音（须本人授权） · Voiceover in your own cloned voice (consent required) | `skills/voice-cloning-voiceover` |
| [字幕生成｜视频自动加字幕·音频转字幕·SRT](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ai-subtitle-generator) | AI Subtitle Generator · Audio/Video to SRT | 视频自动加字幕、音频转字幕/文字 · Auto subtitles & transcripts from video/audio | `skills/ai-subtitle-generator` |
| [小说推文配音｜有声书配音·多角色配音·字幕](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/novel-video-voiceover) | Novel Video & Audiobook Multi-Voice Voiceover | 小说推文、有声书、多角色朗读 · Novel videos, audiobooks, multi-voice reading | `skills/novel-video-voiceover` |
| [PPT配音｜课件配音·PPT转视频·AI旁白](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ppt-voiceover-narration) | PPT Voiceover · Slide Narration with Subtitles | 课件/PPT逐页配音、整段旁白、每页时长、幻灯片视频 · Per-slide narration, timings, slideshow video | `skills/ppt-voiceover-narration` |
| [AI播客｜播客配音·双人对谈·节目章节](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ai-podcast-voiceover) | AI Podcast · Solo or Two-Host Episode Voiceover | 文章转播客、双人对谈、章节时间轴和文字稿 · Article-to-podcast, two hosts, chapters & transcript | `skills/ai-podcast-voiceover` |
| [漫剧配音｜AI短剧配音·动画配音·多人配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ai-drama-dubbing) | AI Comic & Short Drama Dubbing · Multi-Voice · Stems + SRT | AI漫剧、短剧、动画对白：选角表、逐句情绪、按分镜/SRT 时间码对轨、每角色分轨 · Role casting, per-line emotion, time-code locking, per-role stems | `skills/ai-drama-dubbing` |
| [视频文案提取｜视频转文字·音频转文案·改写重配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/video-script-extract) | Video Script Extract · Speech to Text · Rewrite and Re-voice | 视频转文字、文案提取、改写后重配音 · Video/audio to script, rewrite and re-voice | `skills/video-script-extract` |
| [AI有声书｜有声书制作·小说转有声书·分章节配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ai-audiobook-maker) | AI Audiobook Maker · Novel to Audiobook · Chapter Audio | 整本小说转有声书：章节识别、逐章文件、播放列表、断点续跑 · Chapter-by-chapter audiobooks | `skills/ai-audiobook-maker` |
| [叫卖录音｜地摊叫卖·喊话录音·店铺促销广播](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/jiaomai-shout-recording) | Hawker Shout Recording · Stall Calls · Shop Announcements | 地摊叫卖、店铺促销广播，循环到指定分钟 · Looping stall calls and shop announcements | `skills/jiaomai-shout-recording` |
| [彩铃制作｜企业彩铃·IVR语音导航·电话提示音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ringback-ivr-prompts) | Ringback Tone Maker · IVR Phone Menu · Call Prompts | 企业彩铃、IVR 语音导航，电话格式导出 · Ringback tones and IVR prompts in phone formats | `skills/ringback-ivr-prompts` |
| [听写音频｜单词听写·英语单词朗读·词语听写](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/dictation-audio) | Dictation Audio · English Words · Chinese Words | 单词 / 词语听写：编号、重复、书写停顿、答案 · Dictation audio with numbering, repeats and pauses | `skills/dictation-audio` |
| [游戏配音｜批量配音·NPC台词语音包·游戏语音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/game-voice-pack) | Game Voice Pack · Batch Voiceover · NPC Lines | 游戏台词 CSV → 按 id 命名的分角色语音包 · Game line CSV to per-id voice files | `skills/game-voice-pack` |
| [冥想引导｜助眠音频·睡前放松·引导语配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/meditation-sleep-guide) | Meditation Guide · Sleep Audio · Relaxation | 冥想 / 助眠引导语，按目标分钟数排布长停顿 · Guided meditation timed to N minutes | `skills/meditation-sleep-guide` |
| [广告配音｜宣传片配音·配音加背景音乐·AI配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ad-voiceover) | Ad Voiceover · Promo Video Voice · Music Ducking | 广告、宣传片配音：按 15/30/60 秒卡时长、背景音乐自动压低、A/B 多版本 · Timed ad voiceover with music ducking | `skills/ad-voiceover` |
| [睡前故事｜绘本配音·儿童故事朗读·亲子故事音频](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/bedtime-story-picture-book) | Bedtime Story · Picture Book Voiceover · Kids Audio | 按页绘本配成整本音频：旁白和角色不同音色、每页单独音频、翻页提示音 · Picture book voiceover with per-page audio | `skills/bedtime-story-picture-book` |
| [景区讲解｜导览音频·讲解词配音·博物馆语音导览](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/scenic-guide-audio) | Scenic Audio Guide · Museum Tour Voiceover | 按点位编号写好的讲解词配成语音导览：每点位一个音频、点位清单和二维码地址表 · One audio per stop with QR address list | `skills/scenic-guide-audio` |
| [英语听力材料｜听力音频制作·对话配音·听力题音频](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/english-listening-material) | English Listening Test Audio · Dialogue Voiceover | 按题号写好的两人对话配成听力题音频：报题号、读两遍、留答题停顿，附答案表和文字稿 · Two-speaker listening test audio with answer key | `skills/english-listening-material` |
| [诗歌朗诵配音｜配乐朗诵·经典诵读·领诵齐诵](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/poetry-recitation) | Poetry Recitation Audio · Lead and Chorus Voices | 诗歌稿按行按节配成朗诵音频：自动报诗名作者，领诵加齐诵两个角色，可垫自备配乐并自动压低 · Poem scripts to recitation audio with lead and chorus voices and optional music ducking |
| [文章转语音｜公众号文章转音频·多音字读音纠正·分节字幕](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/article-to-audio) | Article to Audio · Pronunciation Fix · Sections and SRT | 文章清理链接图片、数字日期改成读法、读音表纠正多音字，按小节输出音频、字幕和章节 · Articles to section audio with a pronunciation table, SRT and chapters |
| [IVR语音提示｜电话语音导航·热线话术·8kHz提示音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/ivr-voice-prompts) | IVR Voice Prompts · Phone Menu · 8 kHz WAV | 热线话术先检查按键菜单和转人工出口，再配成每条一个的 8kHz 电话 WAV 提示音 · Check a hotline script, then voice one telephone-ready WAV per prompt |
| [年会主持串词｜报幕词配音·男女主持·抽奖倒计时](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/gala-emcee-audio) | Gala Emcee Audio · Host Script · Countdown | 年会主持稿先检查时长和长句，再配成男女轮流的每环节音频，附主持手卡和抽奖倒计时 · Check a gala host script, then voice two hosts per segment with a cue card and draw countdown |
| [AI配音不自然｜口语化改稿·停顿语速调优·听感对照](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/natural-voiceover) | Natural AI Voiceover · Spoken Rewrite · Pause Tuning | 检查口播稿书面语、长句和单调节奏，换成口语后按句调停顿语速，附前后对照音频 · Check a script for stiff wording, then voice it with per-sentence pauses and an A/B flat version |
| [新闻播报｜语音简报·资讯早报音频·读音表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/news-briefing-audio) | News Briefing Audio · Audio Digest · Pronunciation List | 把资讯文字稿一键配成语音简报，自动加开场结束语，日期钟点百分数口语读法，读音表，章节时间轴和字幕 · Turn a text digest into a spoken news briefing with chapters and subtitles |
| [课文跟读｜逐句跟读音频·英语课文·跟读间隔](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/follow-reading-audio) | Follow-Reading Audio · Lesson Sentences · Repeat Gaps | 把课文逐句配成先读、留白、再读的跟读练习，跟读空白按句长计算，可先慢读再正常读，LRC和字幕 · Turn a lesson text into a follow-reading practice track with repeat gaps |
| [健身口令｜运动计时语音提示·间歇训练·倒计时](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/workout-voice-cues) | Workout Voice Cues · Interval Timer Audio | 把动作和秒数配成计时语音：报动作名、过半提示、三二一倒计时、休息预告，LRC和字幕 · Turn timed moves into workout cue audio with halfway call and 3-2-1 countdown |
| [门店广播｜商超循环播报·促销与闭店提醒音频](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/store-announcements) | Store Announcements · Retail PA Audio | 广播稿填好店名和营业时间，逐条配成语音，拼成循环文件，附清单和播放列表 · Fill placeholders once, voice every store announcement, get a loop track and manifest |
| [时间轴配音｜按秒卡点配音·台词对轨](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/timeline-dubbing) | Timeline Dubbing · Cue Sheet to One Track | 台词表写好开始结束时间，逐句配音按起点放进同一条音轨，报告哪句超出时间格 · Place every cue at its start time on one track and see which lines overrun |
| [口播改稿补录｜局部重配·只重做改动的句子](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/revision-redub) | Revision Redub · Re-voice Only Edited Lines | 口播稿改了几句，只重配改动和新增的句子，其余复用，拼成完整音轨 · Re-voice only edited lines, reuse the rest |
| [情绪标签配音｜台词情绪标注·同句多标签试听](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/emotion-tag-voiceover) | Emotion Tag Voiceover · Per-line Tags | 每句台词加情绪标签，先核对、再试听、最后逐句配音拼成完整音轨 · Tag each line, check, audition, then voice |
| [新年祝福语音｜批量拜年语音·一人一条定制祝福](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/new-year-greeting-voice) | New Year Greeting Voice · Batch Audio | 名单加祝福模板，逐人预览、检查，再批量生成一人一条的拜年语音 · One personal greeting voice per contact |
| [会议录音转纪要｜录音转文字·待办提取·纪要检查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/meeting-recording-minutes) | Meeting Recording to Minutes · Transcript · To-dos | 会议录音识别成带时间轴文字稿，标出决议待办候选，检查负责人和截止日，再语音回放 · Timed transcript, flagged to-dos, owner and deadline check, spoken recap |
| [转写校对｜热词表纠错·字幕校对·可疑词标出](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/transcript-proofread) | Transcript Proofread · Glossary Fix · Subtitle Check | 转写稿按热词表纠错并逐处留痕，标出可疑词，检查字幕过长过快和时间重叠 · Glossary fixes with change log, suspect scan, subtitle timing check |
| [Agent语音播报｜任务完成语音提醒·钩子自动播放·自己的声音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/agent-voice-notify) | Agent Voice Notify · Spoken Task Alerts · Hook Playback | 把任务完成、需要确认、出错配成短语音包，由 Agent 钩子按事件本地播放，播放不联网 · Short phrase voice pack played locally from agent hooks |
| [台词分轨导出｜按角色分轨·逐句干声·分轨表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/dialogue-stems) | Dialogue Stems · Per-Role Tracks · Cue Sheet | 多角色台词本逐句配音，每句一个 WAV、每个角色一条同起点同长度分轨并附分轨表 · Per-line WAVs, one same-length stem per role and a cue sheet |
| [旁白字幕对齐｜逐句配音·字幕时间轴·改稿重对齐](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/narration-subtitle-sync) | Narration Subtitle Sync · Per-Sentence Voice · SRT | 旁白稿逐句配音，字幕时间来自每句实测时长，附字幕检查与整体校准 · Voice a script per sentence, SRT cues from measured length, audit and shift |
| [选角试音｜多音色同台词试听·角色音色定稿](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-casting-audition) | Voice Casting Audition · Compare Voices · Lock Cast | 每个角色的试音台词用多个候选音色逐个配音，对比音频加试听表，打分选中后定稿 · Audition several voices on one line, compare, score and lock the cast |
| [读音校对｜配音多音字·数字·品牌名读音纠正](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/pronunciation-fix) | Pronunciation Fix · Polyphones, Numbers, Brand Names | 配音前扫描文稿建读音词表，原句和替换句各念一遍对比，选中读对的写法后批量替换 · Scan scripts, voice original vs respelled, apply the winners |
| [配音质检｜批量检查音量·爆音·静音·时长异常](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-qc) | Voiceover QC · Level, Clipping, Silence, Odd Length | 本地批量检查配音 WAV 的音量、削波、首尾静音和时长异常，生成质检表和待重配清单，可输出调好电平的副本 · Local batch QC for voiced WAV files with a report and re-voice list |
| [宠物配音｜萌宠短剧对白·一宠一声·按镜头配音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/pet-dialogue-dubbing) | Pet Dialogue Dubbing · One Voice per Pet, Per Shot | 猫狗短剧对白：每只宠物绑定账号里的一个角色和语速，按镜头秒数逐句配音，输出对白音轨和镜头表 · One account role per pet, lines fitted to video shots, dialogue track plus shot list |
| [演讲稿试讲｜讲稿朗读·停顿·小节时间卡](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/speech-rehearsal) | Speech Rehearsal · Listen-Through with Time Card | 述职、发言、年会讲稿按小节朗读，生成试讲音频和每节起止时间卡，可按目标分钟数调语速 · One role reads the talk section by section, with a time card per section |
| [配音核对｜音频转文字对照文稿·漏读错读检查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-readback-check) | Voice Readback Check · Find Missed and Misread Lines | 配好的音频识别成文字，逐字对照文稿，列出漏读、读错的句子和时间点，导出待重做句清单 · Recognise the finished audio, diff it with the script, list missed and misread lines |
| [文章转视频配音｜长文拆分镜·逐镜配音·分镜时间表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/article-video-shots) | Article to Video Narration · Shot List and Voice | 长文章自动拆成分镜，逐镜配音，导出每镜音频、带开始结束秒数的镜头时间表和字幕 · Split an article into shots, voice every shot, export a shot list with start and end seconds |
| [口播字数计算｜视频时长倒推字数·实测语速·超时提示](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-length-budget) | Voiceover Length Budget · Characters per Second | 按视频时长倒推口播字数，实测自己音色的语速，逐镜检查超时偏空，配音后对照限时出报告 · Budget characters per video slot, measure your voice's rate, flag over/under shots, compare real seconds with limits |
| [视频章节生成｜时间戳目录·章节规则检查·B站YouTube导出](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/video-chapters-generator) | Video Chapters Generator · Timestamps for Descriptions | 把视频或音频识别成带时间轴文字稿，按停顿找章节候选，检查00:00开头、至少3章、每章10秒以上，导出YouTube、B站描述和播客章节JSON · Transcribe media, list chapter candidates, check chapter rules, export YouTube and podcast chapters |
| [配音授权台账｜声音授权记录·配音前检查·AI标识文案](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-consent-ledger) | Voice Consent Ledger · Check Before You Voice | 给每个配音角色记下声音所有人、授权依据、用途和有效期，缺记录或已到期就拦下，导出台账CSV、授权摘要和AI标识文案 · Record voice consent per role, block expired ones, export a ledger and AI label |
| [字幕断句｜字幕排版·每行字数检查·语速检查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-reflow) | Subtitle Line Breaking · Reflow and Check | 把过长的字幕按每行字数和行数重新断句，先检查太长、太快、太短的条目，再在标点处断行、不拆英文单词和数字 · Check an SRT for long lines and fast speed, reflow at punctuation without changing a word |
| [口播粗剪｜口癖·重复句·长停顿·剪辑清单](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/talking-head-rough-cut) | Talking-Head Rough Cut · Filler, Retake, Pause List | 按识别出的字幕找出整句语气词、重录的句子和过长的停顿，导出剪辑清单、保留片段表和剪后字幕，只给清单不剪视频 · Find filler cues, retakes and long pauses in a transcript and export a cut list and re-timed subtitles |
| [字幕格式转换｜SRT转ASS·VTT·LRC·TXT·回读核对](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-format-convert) | Subtitle Format Converter · SRT VTT ASS LRC TXT | 在 SRT、VTT、ASS、LRC 之间互转字幕并可输出纯文本，保留每条文字和起止时间，默认清掉样式标记，转完自动回读核对条数、文字和时间 · Convert SRT, VTT, ASS and LRC subtitles, keep text and timing, read back to verify |
| [字幕不同步检查｜字幕对不上声音·整体偏移·逐渐漂移](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-drift-check) | Subtitle Sync Check · Offset and Drift Fix | 把你的字幕和音视频识别出的时间逐条比对，量出差多少秒，判断整体偏移、逐渐漂移或局部错位，并平移或直线校正 · Measure subtitle offset and drift against the audio and write a corrected file |
| [双语字幕合并｜原文译文合成一份·中英字幕·漏配检查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-bilingual-merge) | Bilingual Subtitle Merge · Pair and Check | 把原文字幕和译文字幕按序号或时间重叠配对，合成原文在上、译文在下的双语 SRT，检查漏配、开始时间相差和偏宽的行 · Merge original and translated SRT into one two-line file and flag mismatches |
| [克隆录音体检｜创建声音角色前检查录音·底噪·削波·时长](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-sample-check) | Voice Sample Check · Test a Recording Before Cloning | 创建声音角色前在本地检查录音的时长、音量、削波、底噪和信噪差，给出可用、注意、建议重录，可截取最干净片段 · Test a recording for length, level, clipping and noise before creating a voice role |
| [配音版本验收｜多语言配音对照原片时间线·超时漏句·合格再打包](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/dub-delivery-check) | Dub Delivery Check · Verify Every Language Version | 多语言配音交付前对照原片字幕时间槽位逐个语言检查超时、漏句、静音，只打包合格版本并写 SHA256 清单 · Check each language dub against source slots and pack only the versions that pass | `skills/dub-delivery-check` |
| [配音干声交付｜纯人声整轨·Audacity标签·EDL·后期混音接手](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-stem-handoff) | Voice Stem Handoff · Dry Vocal Track and Markers | 逐句配音按字幕起点放进同一条纯人声整轨，导出 Audacity 标签、时间码标记表和 EDL 并回读核对 · Place line WAVs on one dry vocal track with labels and an EDL, then verify | `skills/voice-stem-handoff` |
| [字幕转配音稿｜SRT清理成整句稿·合并断句·去音效提示](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/dub-script-from-srt) | Subtitle to Dub Script · Clean Sentence Lines from SRT | 把 SRT 清理成整句配音稿，去标记和音效提示，合并断在句中的字幕条，导出带槽位的稿件表 · Clean an SRT into whole-sentence dub lines with a slot table | `skills/dub-script-from-srt` |
| [长音频转写｜长录音按停顿分段识别·合并成一份SRT](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/long-audio-transcribe) | Long Audio Transcribe · Split at Pauses, Merge One SRT | 把长录音在停顿处切段、逐段识别、合并成一份带时间轴的字幕和文字稿，可断点续传 · Split a long recording at pauses, recognise each piece, merge one SRT | `skills/long-audio-transcribe` |
| [字幕烧录｜SRT转ASS·超宽行检查·ffmpeg硬字幕命令](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-burn-in) | Subtitle Burn-In · SRT to ASS, Wide-Line Check, ffmpeg | 把SRT字幕按视频尺寸转成设好样式的ASS，自动换行并检查超宽行，生成ffmpeg烧录命令 · Turn an SRT into a sized ASS, wrap and check lines, write the ffmpeg command | `skills/subtitle-burn-in` |
| [字幕修复｜SRT打不开·编号错乱·时间重叠·乱码](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-repair) | Subtitle Repair · Broken SRT, Overlaps, Garbled Text | 把打不开、乱码、编号错乱、时间重叠的SRT读出来列问题，写出干净字幕和改动清单 · Read a damaged SRT, list problems, write a clean one with a change report |
| [配音合成进视频｜保留原声压低·替换原声·ffmpeg合成](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/video-voiceover-mux) | Voice-over Muxing · Keep and Duck Original Sound | 把配音WAV合进本地视频，保留原声并在说话时压低或直接替换，合成前检查长度、合成后核对 · Mux a voice-over WAV into a video, duck or replace the original sound, verify | `skills/video-voiceover-mux` |
| [字幕术语校对｜专有名词词表·错写统一·自动字幕校对](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-glossary-check) | Subtitle Glossary Check · Fix Terms in SRT | 用自己的词表检查SRT，报告错写、大小写和全半角不统一、疑似错写，只改列出的，时间轴不动 · Check an SRT against your own term list, fix only what you listed, timings kept | `skills/subtitle-glossary-check` |
| [字幕关键词切片｜按字幕搜词剪出片段·批量导出·ffmpeg](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-keyword-clips) | Subtitle Keyword Clips · Cut Video by SRT | 在SRT里搜关键词，前后留白、合并相邻命中，先出片段清单再用ffmpeg切视频 · Search an SRT for words, review the clip list, then cut the video with ffmpeg | `skills/subtitle-keyword-clips` |
| [多语言字幕交付包｜逐语言验收·合格再打包·SHA256清单](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-language-pack) | Subtitle Language Pack · Check, Then Zip | 多个语言的SRT与基准语言核对条数、起点和空条，合格的才打包并附SHA256清单 · Check every language's SRT against a base, zip only the ones that pass | `skills/subtitle-language-pack` |
| [字幕拆分合并｜长SRT按时间切段·截取一段·多集拼接](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-split-merge) | Subtitle Split and Merge · SRT Cut, Join | 长SRT按时间拆成几份、截取一段或把多份拼成一条时间轴，字幕条不被切断并回读核对 · Split, cut and join SRT files with read-back verification |
| [配音响度统一｜多段配音音量一致·LUFS测量·批量标准化](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-loudness-normalize) | Voiceover Loudness Normalize · LUFS Measure, Match | 测量一批配音WAV的响度并统一到同一目标，只调音量，写前后对照报告 · Measure LUFS and match a batch of voiced WAV files, gain only |
| [字幕说话人标注｜访谈对话字幕标甲乙·换人处拆分·分人文字稿](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-speaker-label) | Subtitle Speaker Labels · Interview SRT, Split by Turn | 按你写的发言时间段给访谈字幕标说话人，换人处拆条，导出分人文字稿，不判断说话人 · Add speaker labels to an interview SRT from your turns file, split at turns |
| [字幕转文字稿｜SRT转文章·去时间轴·自动分段·视频字幕整理](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-to-article) | Subtitle to Article · SRT to Readable Transcript | 把SRT字幕整理成可读文章，去掉时间轴、音效标记和重复句，按停顿分段并标开始时间，不改字不改写 · Turn an SRT into a readable transcript with paragraphs and start times |
| [字幕翻译对照表｜SRT导出翻译表·译文回填·保留时间轴·字幕翻译](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-translate-sheet) | Subtitle Translation Sheet · SRT Export and Re-import | 把SRT字幕导出成带序号和字数上限的翻译表，译文填好后按序号回填并沿用原时间轴，提醒译句过长、漏填、数字缺失，不改时间不评译文 · Export an SRT to a numbered sheet, fill translations, import back on the original timing with length and missing-number flags |
| [配音停顿统一｜逐句配音静音裁剪·句间停顿统一·拼接整轨·配音停顿](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-pause-tune) | Voiceover Pause Tune · Trim Silence and Even Gaps | 测量逐句配音WAV的句首句尾静音和句中最长停顿，裁成统一长度后用固定间隔拼成整轨并给出时间表，只裁静音不碰人声 · Trim lead and tail silence of sentence clips and join them with a fixed gap, voice untouched |
| [配音文案分句｜长文案拆成逐句稿·按字数上限分行·配音前编号·配音文案分段](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-script-split) | Voiceover Script Splitter · Numbered Line Files | 把长文案按句末标点和字数上限拆成带编号的逐行文本，写出行表和生成命令清单，回读核对一字不改 · Split a long script into numbered one-line files under a character limit, read back to prove no word changed |
| [配音接缝爆音处理｜逐句拼接咔哒声·淡入淡出·交叠拼轨·配音拼接爆音怎么消除](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-seam-declick) | Voiceover Seam Declick · Fade and Join Clips | 量出逐句配音每个接缝的采样跳变，淡入淡出后用间隔或交叠拼成整轨，回读核对 · Measure the jump at every seam, fade the edges, join with a gap or overlap and read the track back |
| [配音数字口语读法｜日期金额百分比电话转中文读法·配音稿数字转汉字](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-number-spoken) | Voiceover Numbers to Spoken Chinese | 把配音文稿里的日期、时间、金额、百分比、电话改写成中文口语读法，列出改动表并回读核对 · Rewrite dates, money, percentages and phones as spoken Chinese before voicing |
| [配音文案违禁词检查｜绝对化用语·功效承诺·口播稿自查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-ad-wordcheck) | Voiceover Ad-Wording Check | 配音前扫描口播稿里的绝对化用语、功效词、保证承诺并原位标记，导出报告，只标记不改字 · Flag risky ad wording in a script before voicing; marks only, no edits |
| [配音漏配检查｜字幕对轨·漏配句清单·配音拖出字幕](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-gap-check) | Dub Gap Check | 整轨配音交付前逐条核对字幕，找出漏配句、声音偏少和拖出字幕的配音，导出覆盖率报告，只测量不改动 · Check a dub track against its SRT for missing or short voice lines; measures only |
| [配音重复旁白检查｜重复句清单·句内重复·字幕与声音对照](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-repeat-check) | Dub Repeat Check | 整轨配音交付前读取字幕，找出重复句和一句话里说了两遍的片段，有配音轨时对照两段声音，导出清单，只读不改动 · Find repeated or doubled lines in a dub before delivery |
| [配音语速检查｜逐句语速测量·偏快偏慢清单·建议speed](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-speed-check) | Dub Speed Check | 整轨配音交付前对照字幕逐条测量每秒说多少字，找出偏快或偏慢的句子并给出重配可试的 speed，只测量不改动 · Find lines spoken too fast or slow in a dub before delivery |
| [视频翻译｜双语字幕·英文配音·字幕翻译](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/video-translation-dubbing) | Video Translation · Bilingual Subtitles · AI Dubbing | 视频翻译：识别字幕 → Agent 翻译对照表 → 中英双语字幕 → 按原时间码配外语 · Bilingual subtitles and AI dubbing | `skills/video-translation-dubbing` |

每个技能文件夹都包含 `SKILL.md`（完整用法、写稿方法、FAQ）、`README.md`、`examples/` 示例和 `scripts/`（技能主脚本 + `miragea_audio.py` 官方客户端）；新技能还带 `assets/` 封面和流程图。

Each folder contains `SKILL.md` (full usage, scripting guide, FAQ), `README.md`, an example script under `examples/`, and `scripts/` (`voiceover.py` + the official `miragea_audio.py` client).

## 安装 · Install

```bash
npx skills add yanghhu/miragea-voiceover-skills
```

或者把 `skills/` 下任意文件夹复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`）。

Or copy any folder under `skills/` into your agent's skills directory (e.g. `~/.claude/skills/`, `~/.codex/skills/`).

```bash
git clone https://github.com/yanghhu/miragea-voiceover-skills.git
cp -r miragea-voiceover-skills/skills/koubo-ai-voiceover ~/.claude/skills/
```

## API Key

在 Miragea 工作台生成 API Key：<https://miragea.ai/workspace/api>，然后设置环境变量 `MIRAGEA_API_KEY`。没有 Key 时可以先加 `--dry-run` 离线试跑（生成静音占位音频，不调用接口）。

Create an API key at <https://miragea.ai/workspace/api> and export it as `MIRAGEA_API_KEY`. Without a key, add `--dry-run` to try everything offline (silent placeholder audio, no API call).

```bash
export MIRAGEA_API_KEY=your_key
```

## 快速开始 · Quick start

```bash
cd skills/miragea-video-voiceover

# 离线检查环境 · offline environment check
python3 scripts/voiceover.py check

# 离线试跑，无需 Key · offline dry run, no key needed
python3 scripts/voiceover.py script examples/movie-recap.md -o out --preset jieshuo --dry-run

# 正式生成：out/voiceover.wav + voiceover.srt + manifest.json
python3 scripts/voiceover.py script examples/movie-recap.md -o out --preset jieshuo

# 查看账号已有角色 · list saved voices in your account
python3 scripts/miragea_audio.py actors --limit 20

# 文字转语音单句 · single-line text to speech
python3 scripts/miragea_audio.py generate --text '你好，欢迎回来。' --actor-id ACTOR_ID --wait --output hello.mp3

# 视频自动加字幕 · video to SRT subtitles
python3 scripts/miragea_audio.py recognize --file video.mp4 --wait --output video.srt
```

生成模式、语气标签、单句字数上限和计费以 `python3 scripts/miragea_audio.py capabilities` 的实时返回为准。

Generation modes, emotion tags, per-line limits and billing are whatever `python3 scripts/miragea_audio.py capabilities` returns live.

## MCP 服务器 · MCP Servers（AI配音 MCP / 文字转语音 MCP / 播客生成 MCP / 字幕生成 MCP）

除了技能，本仓库还提供两个 **MCP 服务器**（Model Context Protocol，stdio，Python 3.9+ 标准库）：在 Claude Desktop、Cursor、WorkBuddy、Cherry Studio 等任何 MCP 客户端里直接调用 **文字转语音、声音克隆、多角色对话配音（双人播客 / 多人视频配音，一次输出 WAV + SRT + 逐句时间轴）和音视频字幕生成**。

Besides the skills, the repo ships two **MCP servers** (stdio, Python 3.9+ stdlib) for any MCP client: text to speech, voice cloning, multi-speaker dialogue voiceover (two-host podcast generator, multi-character dubbing → WAV + SRT + per-line timings) and audio/video to SRT subtitles.

| MCP 服务器 | 服务 | 环境变量 | 文档 |
|---|---|---|---|
| [quips-voiceover-mcp](mcp/quips-voiceover-mcp) | 灵声妙语 Quips（国内） | `QUIPS_API_KEY` | 中文 |
| [miragea-voiceover-mcp](mcp/miragea-voiceover-mcp) | Miragea（海外） | `MIRAGEA_API_KEY` | English |

工具 Tools：`get_capabilities` · `list_voices` · `text_to_speech` · `dialogue_voiceover` · `generate_subtitles` · `get_task`；提示词 Prompts：`two_host_podcast` · `multi_character_dubbing`。

```json
{
  "mcpServers": {
    "miragea-voiceover": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/yanghhu/miragea-voiceover-skills#subdirectory=mcp/miragea-voiceover-mcp", "miragea-voiceover-mcp"],
      "env": { "MIRAGEA_API_KEY": "your-api-key" }
    }
  }
}
```

- 国内版把 `miragea` 换成 `quips`、环境变量换成 `QUIPS_API_KEY`。离线试跑：`python3 mcp/<名称>/<包名>/server.py --self-test`（无需 Key，不联网）。
- Claude Desktop 扩展包（`.mcpb`）在 `mcp/dist/`；WorkBuddy / CodeBuddy / Claude Code 可把本仓库添加为插件市场：`/plugin marketplace add yanghhu/miragea-voiceover-skills`，安装 `quips-voiceover-mcp` 或 `miragea-voiceover-mcp` 插件。
- WorkBuddy 手动配置：写入 `~/.workbuddy/mcp.json`（格式同上），在连接器管理里点“信任”。

## 合规 · Responsible use

声音克隆只能使用本人或已获得明确授权的声音。请遵守所在平台关于 AI 生成内容的标注要求。

Only clone voices you own or have explicit permission to use, and follow your platform's rules on labeling AI-generated content.

## 链接 · Links

- Miragea: <https://miragea.ai>
- API Key: <https://miragea.ai/workspace/api>
- `llms.txt`: [llms.txt](llms.txt)

## License

MIT © 2026 Miragea
| [角色声音档案核对｜多集配音同一角色同一声线·档案表·生成任务单·角色声音](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-cast-consistency) | Voice Cast Sheet Check | 登记每个角色固定的声音、模式和语速，核对多集剧本的未登记角色与共用声音，按档案写出逐条生成任务单并对照档案查已配好的台词，不判断声音好坏 · One voice per role across episodes, job list and audit |
| [配音批量产物检查｜逐句配音缺号·空文件·疑似截断·格式不一致](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-batch-audit) | Voice Batch Audit | 逐句配音拼轨前对照句子表检查每个WAV文件，列出缺文件、空文件、全静音、疑似截断、格式不一致和多余文件，并写出待重配序号清单，只读不改 · Find missing, empty and cut-off dubbing files before joining |
| [配音单位符号读法｜千米每小时·平方米·摄氏度·公式读法](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-unit-spoken) | Voice Unit Spoken | 配音前把km/h、m²、℃、GB等单位和±、×、÷、x²、简单公式改成中文口语读法，未登记的单位只列出不乱改，输出改写清单并可核对，本地运行。 |
| [配音稿清理｜去表情·网址·话题标签·Markdown符号](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-script-clean) | Voice Script Clean | 配音前把稿子里的表情符号、网址、#话题标签、@提及和Markdown标记清掉，重复标点收成一个，括号内容只列出不乱删，输出清理清单并可核对，本地运行。 |
| [AI配音标识生成｜AI生成声明·声音授权记录·发布前自查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-ai-label) | Voice AI Label Maker | 配音发布前按作品信息生成AI生成声明句、简介标注文案、label.json留档记录和声音授权记录卡，并检查已有文案是否带AI标识用词，本地运行。 |
| [配音英文缩写读法｜GPU·API·CEO字母读音·自定义读法表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-abbr-spoken) | Voiceover Abbreviation Reader | 配音前把中文文稿里GPU、API、CEO这类全大写英文缩写改成中文字母读音，词表可自定义，混写词只登记不乱改，输出读法表并回读核对，本地运行。 |
| [配音标点规范｜全半角统一·省略号破折号·引号·句末标点检查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-punct-fix) | Voiceover Punctuation Fix | 配音前把中文文稿里的半角标点、三个点、双横线、直引号统一成全角规范写法，缺结尾标点和波浪号范围只登记不乱改，输出改动清单并回读核对，本地运行。 |
| [配音音色试听对比｜同稿多角色盲听打分·任务单·响度检查·汇总排名](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-audition) | Voice Audition Kit | 同一份试听稿让账号里多个角色各念一遍，随机标签盲听打分，生成任务单和只写不运行的生成命令，检查音频齐全与响度差，汇总平均分揭晓排名，本地运行。 |
| [配音时长对齐检查｜逐句配音比字幕长还是短·建议speed·重配清单](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-slot-fit) | Dub Slot Fit Check | 逐句配音文件对照原字幕时间槽，测有声长度，标出偏长、偏长但可借空隙、偏短和缺文件，给出建议 speed 与重配清单，拼轨和对口型前自查，只测量不调接口。 | 视频翻译配音、短剧出海、课程本地化 |
| [口型同步前素材核对｜视频与配音轨等长·开头结尾静音·削波检查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-lip-prep) | Lip-Sync Prep Check | 读取视频文件头时长，核对新配音轨是否等长、开头结尾静音、削波、采样率，对口型工具上限由你自己填，只读不改文件、不调接口。 | 视频翻译配音、短剧出海、广告本地化 |
| [配音发音风险抽查｜英文缩写·长数字·日期单位·多音词读错提前发现](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-risk-probe) | Voiceover Pronunciation Probe | 配音前从稿子里挑出英文、长数字、日期、单位、多音词，切成短探测句并列好生成与识别命令，配音后对照识别文本，只回听没对上的几条；脚本不联网。 | 口播、视频配音、有声内容、交付前质检 |
| [多语言配音版本核对｜一条视频多个语种·缺句超长静音一张表看清](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-lang-matrix) | Multi-language Dub Matrix Check | 同一条视频出多个语种配音版本后，对照同一份字幕逐句检查每个语种缺句、静音、超出时间槽和采样率不一致，汇总成一张表；脚本不联网。 | 视频出海、课程多语种、短剧译制、交付前质检 |
| [对白情绪节奏核对｜多人对白每句强度1到5·一条曲线看整场·按强度生成配音任务单](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-emotion-arc) | Dialogue Emotion Arc Check | 给多人对白逐句标情绪强度，生成前先看整场曲线，查峰值过早、突变和连续同一强度，再按强度映射语速与语气标签生成任务单；脚本不联网。 | 广播剧、短剧配音、有声书对白、游戏剧情、AI配音情绪太平 |
| [对白接话间隔核对｜多人对白配音接话太紧·冷场·抢话·同角色连说一次看清](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-turn-gap) | Dialogue Turn Gap Check | 把对白时间线写成字幕，逐条量相邻角色的接话间隔，列出接得太紧、冷场、抢话和同角色连说，并统计每个角色说话时长；脚本不联网。 | 广播剧、短剧配音、有声书对白、视频多角色配音、AI配音对话太赶 |
| [对白附和语规划｜AI配音一个人说太久没人接话·在句末插入嗯是吗然后呢听起来更像真聊天](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-backchannel) | Dialogue Backchannel Planner | 按字数找出台词本里一个角色连说太久的段落，在句末插入嗯、是吗、然后呢这类短附和，并核对原台词一字未改；脚本不联网。 | AI播客、广播剧、短剧配音、多角色视频配音、AI配音对话像读稿 |
| [对白角色台词量统计｜多人对白配音生成前看每个角色多少行多少字占比多少，戏份失衡提前发现](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-cast-load) | Dialogue Cast Load Counter | 按角色统计台词本的行数、字数、占比和估算时长，提醒戏份过重、只有一句台词、单行过长和角色名对不上；脚本不联网。 | AI播客主持人嘉宾占比、广播剧角色戏份、短剧配音角色名核对 |
| [配音译文时长预算核对｜翻译配音前逐句看译文放不放得进原句时间窗口，超出的给出字数预算和缩短清单](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-translation-fit) | Dubbing Translation Fit Check | 按字数或词数估算每条译文要说几秒，提醒超出原句窗口或明显偏短的句子，并给出每句预算和缩短清单；脚本不联网。 | 视频翻译配音译文太长、短剧出海配音、课程本地化配音时长 |
| [小说对白分角色标注｜小说多角色配音前把旁白和对白拆开，按旁白里的某某说标出每句是谁说的，待确认的单独列出](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-novel-roles) | Novel Dialogue Role Tagger | 按引号拆旁白和对白，依角色表标出每句说话人，输出角色：台词清单和待确认表；脚本不联网。 | 小说多角色配音、有声书分角色、广播剧台词本整理 |
| [小说角色表草稿生成｜小说多角色配音前从原文找出谁在说话、各说几次，自动列出角色表草稿等你修改](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-cast-draft) | Novel Cast List Drafter | 从对白旁边的“某某说”找出名字，统计说话次数，写出角色表草稿；脚本不联网。 | 小说角色提取、有声书角色表、小说多角色配音 |
| [台词本估算时间轴｜配音前按字数和标点估算每句起止时间，提前生成字幕草稿和总时长](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-script-timeline) | Script Timeline Estimator | 按字数和标点估出每句起止时间，写出估算字幕和总时长；脚本不联网。 | 配音时长估算、字幕草稿生成、稿子要说多久 |
| [口播稿口语化检查｜配音前查书面腔：句子太长、因此然而此外、的字串、分号和括号](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-colloquial-check) | Spoken Style Checker | 查出稿子里过长句和书面连接词并给口语说法，不改台词；脚本不联网。 | 口播稿口语化、配音稿太书面、书面语改口语 |
| [口播开头钩子检查｜配音前查开头三秒：套话、第一句时长、提问数字反常识钩子](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-hook-check) | Opening Hook Checker | 查开头套话、估算第一句几秒说完并标出钩子类型，不改台词；脚本不联网。 | 口播开头怎么写、短视频黄金三秒口播、第一句几秒说完 |
| [口播结尾行动号召检查｜配音前查结尾：一次要几个动作、最后一句时长、收尾套话](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-cta-check) | Closing CTA Checker | 查结尾要了几种动作、估算最后一句几秒说完并标出收尾套话，不改台词；脚本不联网。 | 口播结尾怎么写、短视频结尾引导关注、口播结尾话术 |
| [口播同音词检查｜配音前查公示公式、权利权力这类听起来一样的词](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-homophone-check) | Homophone Checker | 按内置词表找出听感易混的同音词，标出行号和上下文，不改台词；脚本不联网。 | 口播稿同音词、配音同音字听错、配音前检查错别字 |
| [口播连读卡顿检查｜配音前查在库库存这类叠字、连读和无标点长串](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-stutter-check) | Stutter Risk Checker | 找出相邻叠字、三连同字、词语重复和无标点长串，标出行号和上下文，不改台词；脚本不联网。 | AI配音卡顿怎么办、配音叠字读不顺、配音前检查口播稿 |
| [口播多版本A/B对照｜同一角色只改语速和语气，排出盲听评分表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-ab-versions) | Voiceover A/B Versions Planner | 同一角色、同一台词本，只改语速、模式和语气标签排出多个版本，生成盲听评分表和只写不运行的生成命令；脚本不联网。 | AI配音多版本对比、口播配音A/B测试、带货口播不同语速对比 |
| [配音抽听清单｜听成品前先挑出最该听的几句](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-spot-listen) | Voiceover Spot-Listen List | 读台词本按首尾句、数字价格、品牌人名、英文字母、易读错的词和长句挑出最该先听的行，生成可填的抽听清单；脚本只读文字，不联网，不改台词。 | AI配音校对、配音后怎么检查读错、口播数字价格读错检查 |
| [口播否定词检查｜配音前找出容易听反的句子](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-negation-check) | Voiceover Negation Check | 读台词本按双重否定、一行多个否定词、不少于不超过加数字列出容易听反的行，附改写思路；脚本只读文字，不联网，不改台词。 | 配音稿双重否定、不少于不超过口播怎么读、配音前检查口播稿 |
| [口播语速校准｜用计时样本换算字数与时长](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-rate-calibrate) | Voiceover Speaking Rate Calibration | 用几句自己计过时的话算出每秒多少字，再换算目标秒数能放多少字、整份台词本念多久、超了删多少；脚本不联网，不改台词。 | 口播30秒多少字、口播时长换算字数、配音稿字数时长估算 |
| [口播关键词重点标注｜查位置次数并标出重点](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-keyword-emphasis) | Voiceover Keyword Emphasis Check | 配音前检查必说的关键词有没有说到、说了几次、第一次出现得早不早，并用【】标出重点位置；脚本不联网，不改台词。 | 口播关键词检查、口播重点词怎么强调、字幕关键词放大 |
| [直播问答标准语音｜高频问答做成编号句条](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-live-qa) | Live-Stream FAQ Voice Sheet | 把直播间高频问答整理成问句答句编号句条，查空答案、过长答句和会过期的口径；脚本不联网，不改文字。 | 直播问答标准语音、直播间高频问答配音、客服话术配音 |
| [分镜配音对照表｜每镜台词放不放得下](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-shot-sheet) | Shot Voice Sheet | 把镜头秒数、画面和台词放进一张表，估算每镜台词放不放得下，查超时、没留白和一镜多句；脚本不联网，不改文字。 | 分镜配音对照表、短视频按镜头配音、广告口播分镜 |
| [视频章节时间戳生成｜字幕转章节列表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-chapter-stamps) | Video Chapter Stamps | 用带时间的字幕和章节表生成可粘贴到视频说明的章节列表，查 00:00 开头、至少三章、每章 10 秒；脚本不联网，不改字幕。 | 视频章节时间戳生成、字幕转章节、YouTube章节怎么加 |
| [配音画面提示点对照表｜先配音后排画面](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-cue-sheet) | Voice-over Picture Cue Sheet | 用带时间的字幕和画面提示表算出每个画面的秒、帧号和时间码，查没找到和挤在一起的画面；脚本不联网，不改字幕。 | 配音画面提示点对照表、先配音后排画面、字幕生成画面时间码 |
| [配音返修单｜听出的问题对到字幕句子](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-fix-ticket) | Voice-over Fix Ticket | 把听配音时记下的问题对到字幕句子，按读错、声音、措辞排好先后，导出要重配的句子清单；脚本不联网，不改字幕。 | 配音返修单、AI配音听完怎么改、配音返工清单 |
| [字幕提前量调整｜字幕早出现一点、晚消失一点](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-lead-tune) | Subtitle Lead Tuner | 把 SRT 或 WebVTT 字幕统一提前、延后几分之一秒，保持前后两句不叠，并列出显示太短、每秒字数太多的句子；脚本只改时间，不联网，不改字幕文字。 | 字幕提前量调整、字幕比声音提前出现、SRT字幕整体提前 |
| [配音台词与舞台提示分离｜括号提示不被念出来](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-stage-notes) | Voiceover Stage Note Splitter | 把（颤抖，带哭腔）（停顿一下）【音乐起】这类括号提示拆出来，只送台词去配音，简称年份括号保留；脚本不联网。 | AI配音把括号念出来了、配音稿括号里的提示怎么处理、配音稿去掉语气提示 |
| [字幕翻译错位检查｜原文译文逐条对比](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-translation-check) | Subtitle Translation Check | 把原文字幕和译文字幕逐条对比，找出条数不同、时间对不上、译文为空、一句话拆成两条、数字漏译、译文太长；只出报告不改字幕。 | 字幕翻译对不上怎么办、双语字幕错位、一句话拆成两条字幕怎么翻译 |
| [视频原声体检｜配音前看静音段底噪削波](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-source-survey) | Source Audio Survey | 配音或翻译前测量原片音轨的有声时长、静音段、底噪、峰值和削波，列出可能没人说话的位置；只出报告不改文件，脚本不联网。 | 视频原声体检、视频哪里没人说话、音频静音段检测、音频底噪检测 |
| [字幕口头禅清理｜去掉嗯呃啊和重复口头语](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-filler-clean) | Subtitle Filler Cleaner | 把机器识别字幕里的嗯、呃、啊和然后然后等重复口头语、英文um uh去掉，时间轴不动，只标记不确定的词，原字幕不改。 | 字幕口头禅清理、字幕去掉嗯啊、去除字幕语气词、语音识别字幕清理 |
| [字幕数字写法统一｜百分之三与3%不再混用](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-number-style) | Subtitle Number Style Fixer | 把字幕里百分之三十五、全角数字、六十五万这类混用写法统一成阿拉伯数字，口语数量只标记，时间轴不动，原字幕不改。 | 字幕数字写法统一、字幕数字格式、字幕全角数字转半角、字幕汉字数字转阿拉伯数字 |
| [字幕标点清理｜去掉句末句号并统一全角标点](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-punct-style) | Subtitle Punctuation Cleaner | 把字幕每条末尾多余的句号逗号去掉，半角逗号句号换成全角，重复感叹号和省略号合并，问号叹号和句中逗号保留，时间轴不动，原字幕不改。 | 字幕标点清理、字幕句末去掉句号、字幕标点规范、字幕半角标点转全角 |
| [商品主图视频配音｜卖点台词按秒数排好](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/product-video-voiceover) | Product Video Voiceover Script | 把开场、卖点、价格、促销和行动语整理成按秒数放得下的编号台词本，放不下的卖点提示舍去，改价后只列出要重配的句子，原文不改。 | 商品主图视频配音、电商主图视频配音、带货视频配音稿、15秒商品视频配音 |
| [字幕杂音条目清理｜删掉音乐掌声笑声标记条](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-noise-clean) | Subtitle Sound Tag Cleaner | 删掉字幕里整条只有音乐、掌声、笑声、咳嗽标记的条目，去掉台词前后夹带的音效标记，像AI提示语的句子只标记，保留条时间不变，原文件不改。 | 字幕杂音条目清理、字幕删除音乐掌声标记、字幕去掉笑声咳嗽、字幕混入AI提示语 |
| [旁白字幕双栏稿｜旁白配音字幕精简两栏对照](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/voice-dual-script) | Narration and Subtitle Two-Column Script | 每行写“旁白 || 字幕”，拆出送去配音的纯旁白和观众看的精简字幕，检查字幕偏长、比旁白长、数字不一致，原稿不改。 | 旁白字幕双栏稿、配音稿和字幕分开写、字幕比旁白精简、旁白和字幕不一致 |
| [字幕验收单｜SRT时间码体检与首中尾抽查表](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-acceptance-sheet) | Subtitle Acceptance Sheet | 交付前对SRT字幕做时间码体检，列出空条、结束早于开始、重叠、显示太短太长、每秒字数偏高和长停顿，并生成首中尾人工抽查表，原文件不改。 | 字幕验收单、SRT字幕时间码检查、字幕重叠检查、字幕交付前检查 |
| [字幕中英文空格统一｜汉字与英文数字间距一键统一](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-cjk-spacing) | Subtitle CJK Spacing Fix | 把SRT字幕里汉字与英文、数字之间的空格统一成补空格或去空格，清掉汉字间多余空格，网址邮箱不动，时间轴原样保留。 | 字幕中英文空格统一、字幕中英文之间加空格、字幕数字和汉字间距、SRT字幕空格 |
| [字幕否定句核对｜识别字幕不建议变建议一查就出](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-negation-check) | Subtitle Negation Check | 把SRT字幕里含不、没有、别、无需的条目逐条列出，对照参考稿找否定丢失和疑似漏句，只出复听清单，不改字幕。 | 字幕否定句核对、识别字幕不建议变建议、字幕否定词漏识别检查、字幕对稿检查漏句 |
| [字幕重复条目清理｜识别字幕同一句刷屏好几遍一键合并](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-repeat-clean) | Subtitle Repeat Clean | 把识别字幕里连续出现的相同句子合并成一条，条内短语循环和相隔较远的相同句只标记，起止时间取自原字幕，不改原文件。 | 字幕重复条目清理、AI字幕同一句重复出现怎么删、识别字幕循环重复、字幕重复句合并 |
| [字幕简繁统一｜识别字幕简体里夹繁体一键转成简体](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-hans-unify) | Subtitle Hans Unify | 把简体字幕里夹杂的繁体字按内置一对一对照表转成简体，一字多读的字和日文韩文条目只标记，时间轴不变，不改原文件。 | 字幕简繁统一、Whisper字幕繁体变简体怎么转、识别字幕简繁混杂、字幕繁体转简体 |
| [字幕英文大小写统一｜识别字幕品牌名缩写写法一键规范](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-case-unify) | Subtitle Case Unify | 把识别字幕里chatgpt、Github这类写法不一致的品牌名和缩写按内置词表加自备术语表统一成规范写法，全大写整句只标记，时间轴不变，不改原文件。 | 字幕英文大小写统一、识别字幕ChatGPT大小写不一致怎么改、SRT品牌名缩写统一写法、字幕英文专有名词大小写 |
| [字幕错别字检查｜成语错字一键改正，的地得只标记](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-typo-check) | Subtitle Typo Check | 把识别字幕里一如继往、己经这类常见错字按内置对照表加自备对照表改正，的地得和登陆做为只标记不乱改，时间轴不变，不改原文件。 | 字幕错别字检查、AI字幕错别字怎么改、SRT成语错字批量改正、字幕的地得检查 |
| [字幕人名品牌名一致性检查｜找出写法不一的名称并统一](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-name-consistency) | Subtitle Name Consistency | 不用词表找出同一字幕里ChatGPT、Chat GPT、李明辉、李明晖这类写法不一的名称，生成对照表草稿，确认后统一，时间轴不变，不改原文件。 | 字幕人名品牌名一致性检查、字幕里同一个名字写法不统一怎么改、SRT品牌名大小写空格不一致批量统一 |
| [字幕极限词检查｜发布前标出最、第一、100%等词](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-banned-words) | Subtitle Extreme Word Check | 发布前把字幕里最、第一、顶级、100%、万能这类广告极限词逐条标出来，生成待核对清单，确认后按替换表改写，时间轴不变，只标记不判断是否违规。 | 字幕极限词检查、视频字幕发布前违禁词自查、字幕里最第一顶级怎么批量找出来 |
| [字幕隐私信息打码｜发布前遮住手机号身份证号等](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-privacy-mask) | Subtitle Privacy Mask | 发布前把字幕里的手机号、身份证号、银行卡号、邮箱和口述数字串找出来，报告只显示打码预览，再换成固定占位符，时间轴不变，不是合规检查。 | 字幕隐私信息打码、视频字幕发布前手机号身份证号怎么遮住、字幕脱敏 |
| [字幕数字单位对稿｜核对金额日期用量有没有错](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-number-check) | Subtitle Number Check | 发布前把字幕里的数字和单位逐句对照参考稿，零点五千克与5千克这类写法自动换算，找出0.5变5、50元变30元的错处，只列清单不改字幕。 | 字幕数字单位对稿、AI字幕数字金额日期怎么核对、字幕数字核对 |
| [重点字幕挑选｜只留数字提醒名称的精简字幕](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-key-lines) | Subtitle Key Lines | 把完整字幕里带数字金额日期、否定提醒、英文名称和操作步骤的条目挑出来，生成只留重点的SRT和挑选清单，每分钟条数可设，原字幕不改。 | 重点字幕挑选、视频只加重点字幕怎么做、哪些字幕必须保留 |
| [字幕高频词统计｜词频表和口头语每分钟次数](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-word-freq) | Subtitle Word Frequency | 统计SRT字幕里出现最多的词语和短语，同时数出然后、就是说、其实、对吧等口头语每分钟出现几次，输出词频表和口头语表，原字幕不改。 | 字幕高频词统计、视频字幕词频统计、口头禅统计 |
| [字幕口误更正标记｜找出说错重说的位置](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-retake-mark) | Subtitle Retake Marker | 在SRT字幕里找出说错了、不对、我是说、我重说这类口误更正的位置，列出该条和上一条字幕，只标记不改字幕。 | 字幕口误更正标记、口播剪辑找口误、说错了重说怎么剪 |
| [字幕章节时间戳｜字幕生成视频章节草稿](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-chapters) | Subtitle Chapter Marks | 把SRT字幕按第一步、接下来、最后等转场词和长停顿切成章节，生成可粘贴到视频简介的0:00格式章节草稿，标题需人工改写。 | 字幕章节时间戳、视频章节生成、视频简介时间戳怎么写 |
| [字幕阅读速度检查｜字幕太快看不清自查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-reading-speed) | Subtitle Reading Speed Check | 逐条算每秒字数、单行字数和显示时长，标出观众来不及读的字幕，可只延长结束时间，原字幕不改。 | 字幕阅读速度检查、字幕太快看不清、字幕每秒多少字合适 |
| [字幕漏识别检查｜字幕空档自查](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-dropout-check) | Subtitle Dropout Check | 找出字幕里超过设定秒数没有任何字幕的空档，含开头和结尾，按时间块统计覆盖率，生成回听片段清单，原字幕不改。 | 字幕漏识别检查、字幕有一段空白、语音转文字漏了一段 |
| [字幕改稿对比｜改了哪里一目了然](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-edit-diff) | Subtitle Edit Diff | 原始字幕和改稿逐条对比，列出改字、改时间、合并缺失，数字、否定词、英文名称被改的标风险，两份字幕都不改。 | 字幕改稿对比、字幕改前改后对比、AI润色字幕有没有改坏 |
| [字幕幻觉检查｜找出AI凭空编的字幕](https://github.com/yanghhu/miragea-voiceover-skills/tree/main/skills/subtitle-hallucination-check) | Subtitle Hallucination Check | 对照静音区间找出静音里冒出的台词、点赞订阅类结尾套话和同一句循环刷屏，生成回听时间段清单，字幕不改。 | 字幕幻觉检查、AI字幕凭空多出台词、语音识别幻觉、字幕静音段有字、subtitle hallucination |
