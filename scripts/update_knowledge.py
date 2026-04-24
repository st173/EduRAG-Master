"""
知识库更新脚本
添加最新的考研、雅思、托福相关知识
"""
import sys
import os
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.services.knowledge_base import KnowledgeBaseService
from src.models.document import ExamType


# 2024-2025 最新考研英语知识
KAOYAN_KNOWLEDGE = [
    {
        "title": "2025考研英语大纲解析与备考策略",
        "content": """
2025考研英语大纲解析与备考策略

一、考试结构与分值分布
考研英语一：
- 完形填空：20题，每题0.5分，共10分
- 阅读理解：4篇传统阅读，每篇5题，共40分；新题型5题，共10分
- 翻译：英译汉，共10分
- 写作：小作文10分，大作文20分，共30分

考研英语二：
- 完形填空：20题，每题0.5分，共10分
- 阅读理解：4篇传统阅读，每篇5题，共40分；新题型5题，共10分
- 翻译：英译汉，共15分
- 写作：小作文10分，大作文15分，共25分

二、2025年大纲变化要点
1. 词汇要求保持5500词左右
2. 阅读材料更注重学术性和时效性
3. 写作话题更贴近社会热点

三、备考时间规划
基础阶段（3-6月）：
- 背诵考研核心词汇
- 学习语法长难句
- 精读历年真题文章

强化阶段（7-9月）：
- 刷历年真题（2010-2024年）
- 总结各题型解题技巧
- 开始练习写作

冲刺阶段（10-12月）：
- 模拟考试训练
- 查漏补缺
- 背诵作文模板

四、各题型备考要点
阅读理解：
- 每天精读1-2篇文章
- 总结同义替换词汇
- 分析错题原因

写作：
- 积累高级词汇和句型
- 准备各类话题素材
- 每周练习2-3篇作文
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "备考规划",
    },
    {
        "title": "考研英语阅读理解六大题型解题技巧",
        "content": """
考研英语阅读理解六大题型解题技巧

一、主旨大意题
识别标志：mainly about, main idea, best title, purpose
解题方法：
1. 关注文章首段和各段首句
2. 寻找反复出现的关键词
3. 排除细节选项和范围过大的选项
答题口诀：首段首句看主旨，反复出现是关键

二、细节事实题
识别标志：according to, the author mentions, which of the following
解题方法：
1. 根据题干关键词定位原文
2. 仔细阅读定位句及上下文
3. 注意同义替换，不选原文照搬的选项
答题口诀：定位准确是关键，同义替换要识别

三、推理判断题
识别标志：infer, imply, suggest, conclude
解题方法：
1. 基于原文进行合理推断
2. 不能过度推断或主观臆断
3. 答案必须有原文依据
答题口诀：推理要有依据，不可过度延伸

四、词义猜测题
识别标志：the word/phrase means, closest in meaning to
解题方法：
1. 找出词所在句子
2. 分析上下文逻辑关系
3. 利用同位语、定语从句等解释
答题口诀：上下文找线索，逻辑关系助理解

五、态度观点题
识别标志：attitude, tone, view, agree/disagree
解题方法：
1. 识别表示态度的形容词和副词
2. 关注转折词后的观点
3. 区分作者态度和文中人物态度
常见态度词：
- 正面：positive, supportive, favorable, optimistic
- 负面：negative, critical, skeptical, pessimistic
- 中立：neutral, objective, impartial

六、例证题
识别标志：the example is used to, mention...to
解题方法：
1. 找到例子所在位置
2. 找到例子证明的观点（通常在例子前）
3. 选择与观点一致的选项
答题口诀：例子为观点服务，答案在例子前后
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "阅读理解",
    },
    {
        "title": "考研英语长难句分析方法",
        "content": """
考研英语长难句分析方法

一、长难句分析步骤
1. 找主干：确定主语、谓语、宾语
2. 识修饰：识别定语、状语、补语
3. 理逻辑：理解各成分之间的关系
4. 调语序：按照中文习惯调整翻译

二、常见句型结构

1. 定语从句
识别：关系词 who, which, that, whose, where, when
分析方法：找到先行词，理解从句对先行词的修饰
例句：The book which I bought yesterday is very interesting.
分析：which I bought yesterday 修饰 book

2. 名词性从句
包括：主语从句、宾语从句、表语从句、同位语从句
识别：that, whether, what, who, how, why 等引导
例句：What he said is true.（主语从句）
分析：What he said 作主语

3. 状语从句
类型：时间、地点、原因、结果、目的、条件、让步
识别：when, where, because, so that, if, although 等
例句：Although he is old, he works hard.
分析：Although 引导让步状语从句

4. 非谓语动词
包括：不定式(to do)、动名词(doing)、过去分词(done)
功能：作主语、宾语、定语、状语、补语
例句：The man standing there is my teacher.
分析：standing there 作定语修饰 man

三、长难句分析实例
例句：The decision which was announced by the government yesterday has caused widespread concern among people who are worried about its impact on their daily lives.

分析步骤：
1. 主干：The decision has caused widespread concern
2. 修饰1：which was announced by the government yesterday（定语从句修饰 decision）
3. 修饰2：among people（介词短语作状语）
4. 修饰3：who are worried about its impact on their daily lives（定语从句修饰 people）

翻译：政府昨天宣布的决定在担心其对日常生活影响的人们中引起了广泛关注。

四、练习建议
1. 每天分析2-3个长难句
2. 先不看翻译自己分析
3. 对照参考译文检查
4. 总结常见句型结构
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "语法长难句",
    },
    {
        "title": "考研英语写作高分模板与句型",
        "content": """
考研英语写作高分模板与句型

一、小作文模板

1. 建议信
Dear [收信人],

I am writing to express my views on [话题]. As [身份], I would like to offer some constructive suggestions.

First and foremost, it would be advisable to [建议1]. This measure would effectively [效果1].

Furthermore, I recommend that [建议2]. By doing so, we can [效果2].

I sincerely hope that these suggestions will be taken into consideration. I am looking forward to your favorable reply.

Yours sincerely,
Li Ming

2. 道歉信
Dear [收信人],

I am writing to express my sincere apology for [道歉原因].

The reason for this is that [解释原因]. I fully understand that this has caused [造成的影响].

To make up for my mistake, I will [补救措施]. I assure you that such incidents will not happen again.

Please accept my heartfelt apology. I would appreciate it if you could give me a chance to make amends.

Yours sincerely,
Li Ming

二、大作文模板（图画作文）

1. 首段：描述图画
As is vividly depicted in the cartoon, [描述图画内容]. Simple as the picture is, it conveys a profound message that [图画寓意].

2. 中间段：分析原因
What accounts for this phenomenon? From my perspective, several factors contribute to this issue.

To begin with, [原因1]. This is mainly because [进一步解释].

Moreover, [原因2]. A case in point is that [举例说明].

Last but not least, [原因3]. This factor cannot be ignored.

3. 结尾段：给出建议
In light of the analysis above, effective measures should be taken to address this problem.

On the one hand, [建议1]. The authorities should take the lead in this regard.

On the other hand, [建议2]. Every individual should also bear the responsibility.

Only through joint efforts can we [预期效果].

三、高分句型

1. 开头句型
- It is universally acknowledged that...
- There is no denying that...
- Recently, the issue of... has aroused wide concern.
- Along with the rapid development of..., ...has become a hot topic.

2. 衔接句型
- Furthermore/Moreover/In addition/Besides...
- However/Nevertheless/On the contrary...
- Therefore/Thus/Consequently/As a result...
- For instance/For example/A case in point is...

3. 结尾句型
- In conclusion/To sum up/In short...
- From what has been discussed above, we can draw the conclusion that...
- It is high time that we took measures to...

四、写作高分词汇替换
- good → beneficial, favorable, positive
- bad → harmful, detrimental, negative
- important → significant, crucial, vital
- think → believe, argue, maintain
- get → acquire, obtain, gain
- use → utilize, employ, apply
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "写作",
    },
    {
        "title": "考研英语翻译技巧与方法",
        "content": """
考研英语翻译技巧与方法

一、翻译基本原则
1. 忠实原文：准确理解原文含义
2. 通顺表达：符合中文表达习惯
3. 完整传达：不遗漏重要信息

二、常用翻译技巧

1. 词类转译法
英语名词 → 中文动词
例：The realization of his dream made him happy.
译：实现了梦想使他很高兴。

2. 增词法
根据中文表达需要适当增词
例：He is preparing for the examination.
译：他正在为期末考试做准备。（增加"期末"使语义完整）

3. 减词法
省略英语中的冠词、代词等
例：He shrugged his shoulders.
译：他耸了耸肩。（省略"他的"）

4. 顺译法
按照英语原文顺序翻译
例：He came in and sat down.
译：他进来坐下。

5. 逆译法
调整语序，符合中文习惯
例：I was surprised when I heard the news.
译：听到这个消息时，我很惊讶。

6. 分译法
将长句拆分为多个短句
例：The man who is standing under the tree is my uncle.
译：那个人站在树下，是我叔叔。

三、特殊结构翻译

1. 被动语态
英语多用被动，中文多用主动
例：The problem has been solved.
译：问题已经解决了。（或：人们已经解决了这个问题。）

2. 定语从句
前置翻译或后置翻译
例：The book which you lent me is very interesting.
译：你借给我的那本书很有趣。（前置）
例：He has a friend who is a doctor.
译：他有个朋友，是个医生。（后置）

3. 比较结构
as...as：和...一样
more than：超过，不仅仅是
例：The task is more difficult than we expected.
译：这项任务比我们预期的更困难。

四、翻译练习方法
1. 先理解后翻译
2. 对照参考译文
3. 总结常见错误
4. 积累翻译技巧
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "翻译",
    },
]


# 雅思最新知识
IELTS_KNOWLEDGE = [
    {
        "title": "2025雅思考试全面解析与备考指南",
        "content": """
2025雅思考试全面解析与备考指南

一、考试类型
1. 学术类（Academic）：适用于留学申请
2. 培训类（General Training）：适用于移民和工作

二、考试结构
听力（30分钟+10分钟誊写）：
- 4个部分，40道题
- 分值：0-9分

阅读（60分钟）：
- 学术类：3篇学术文章，40道题
- 培训类：3个部分，40道题
- 分值：0-9分

写作（60分钟）：
- Task 1：图表描述（学术类）/书信写作（培训类），20分钟，150词
- Task 2：议论文，40分钟，250词
- 分值：0-9分

口语（11-14分钟）：
- Part 1：日常话题问答（4-5分钟）
- Part 2：个人陈述（3-4分钟）
- Part 3：深入讨论（4-5分钟）
- 分值：0-9分

三、2025年考试趋势
1. 听力：语速略有加快，口音多样化
2. 阅读：文章话题更广泛，题型更灵活
3. 写作：Task 2话题更贴近社会热点
4. 口语：更注重语言的自然流畅度

四、备考时间规划
基础阶段（1-2个月）：
- 背诵雅思核心词汇（5000-6000词）
- 熟悉各题型特点
- 练习基础语法

强化阶段（2-3个月）：
- 分项练习各科题型
- 总结解题技巧
- 积累写作和口语素材

冲刺阶段（1个月）：
- 模拟考试训练
- 查漏补缺
- 调整考试状态

五、目标分数对应能力
6.0分：合格水平，基本交流无障碍
6.5分：良好水平，大多数学校入学要求
7.0分：优秀水平，名校入学要求
7.5分以上：卓越水平，顶尖名校要求
""",
        "exam_type": ExamType.IELTS,
        "question_type": "备考规划",
    },
    {
        "title": "雅思听力高分技巧与题型解析",
        "content": """
雅思听力高分技巧与题型解析

一、题型分类与解题技巧

1. 填空题（Form Completion/Note Completion）
特点：根据听力内容填写缺失信息
技巧：
- 预读时圈出关键词
- 预测空格词性（名词/数字/形容词）
- 注意字数限制（通常NO MORE THAN TWO WORDS）
- 检查拼写和语法

2. 选择题（Multiple Choice）
特点：从选项中选择正确答案
技巧：
- 先读题干，再看选项
- 注意同义替换
- 排除明显错误选项
- 听到所有选项后再做选择

3. 匹配题（Matching）
特点：将信息与选项匹配
技巧：
- 快速浏览所有选项
- 注意选项中的关键词
- 听到匹配信息立即标记

4. 地图题（Map/Plan Labelling）
特点：根据描述标注地图
技巧：
- 先确定起点和方向
- 注意方位词：north, south, opposite, next to, behind
- 跟随说话者的移动路线

5. 流程图题（Flow Chart）
特点：按顺序填写流程步骤
技巧：
- 注意顺序词：first, then, after that, finally
- 预测每空的词性

二、高频场景词汇

1. 租房场景
landlord, tenant, deposit, rent, lease, furnished, utilities

2. 学术场景
lecture, seminar, tutorial, dissertation, thesis, deadline, extension

3. 旅游场景
reservation, accommodation, itinerary, excursion, brochure, discount

4. 图书馆场景
borrow, renew, overdue, fine, reference, periodical, catalogue

三、听力提分要点
1. 预读题目：利用一切时间预读
2. 抓关键词：人名、地名、数字、时间
3. 注意同义替换：录音与题目表达不同
4. 跟上节奏：不要纠结错过的题目
5. 检查答案：注意拼写和语法

四、常见错误与避免方法
1. 拼写错误：平时多练习易错词
2. 字数超限：注意题目要求
3. 答案遗漏：保持专注，跟上节奏
4. 语法错误：注意单复数、时态
""",
        "exam_type": ExamType.IELTS,
        "question_type": "听力",
    },
    {
        "title": "雅思阅读高分技巧与题型攻略",
        "content": """
雅思阅读高分技巧与题型攻略

一、题型分类与解题技巧

1. 判断题（True/False/Not Given）
True：与原文信息一致
False：与原文信息矛盾
Not Given：原文未提及或无法判断
技巧：
- 找准定位句
- 严格按原文判断，不主观臆断
- Not Given不等于"文中没说"

2. 填空题（Summary Completion）
技巧：
- 分析空格词性
- 在文中定位相关段落
- 注意字数限制

3. 匹配题（Matching）
类型：
- 段落信息匹配（Which paragraph contains...）
- 人名观点匹配
- 句子结尾匹配
技巧：
- 先做其他题型，熟悉文章后再做匹配
- 注意同义替换

4. 选择题（Multiple Choice）
技巧：
- 先读题干，再看选项
- 找准定位句
- 排除法

5. 标题匹配题（List of Headings）
技巧：
- 关注段落首句和末句
- 找出段落主旨
- 不要被细节干扰

二、阅读策略

1. 略读（Skimming）
目的：了解文章大意和结构
方法：快速浏览标题、首段、各段首句

2. 扫读（Scanning）
目的：定位具体信息
方法：带着问题找关键词

3. 精读（Intensive Reading）
目的：理解细节和推理
方法：仔细阅读相关句子

三、时间分配建议
- 总时间：60分钟
- 每篇文章：20分钟
- 建议顺序：先做填空题和判断题，再做匹配题和选择题

四、高频同义替换
- important → significant, crucial, vital
- difficult → challenging, demanding
- help → assist, aid, facilitate
- change → alter, modify, transform
- use → utilize, employ, apply
- show → demonstrate, indicate, reveal
- problem → issue, challenge, difficulty
- result → outcome, consequence, effect
""",
        "exam_type": ExamType.IELTS,
        "question_type": "阅读",
    },
    {
        "title": "雅思写作Task 2高分技巧与模板",
        "content": """
雅思写作Task 2高分技巧与模板

一、题目类型
1. 观点类（Opinion Essay）
Do you agree or disagree?
To what extent do you agree or disagree?

2. 讨论类（Discussion Essay）
Discuss both views and give your own opinion.

3. 问题解决类（Problem-Solution Essay）
What are the causes and solutions?

4. 优缺点类（Advantages-Disadvantages Essay）
Discuss the advantages and disadvantages.

二、文章结构（250词以上）

1. 开头段（40-50词）
- 背景引入
- 改写题目
- 表明观点（如适用）

2. 主体段1（80-100词）
- 主题句
- 解释说明
- 举例论证
- 小结

3. 主体段2（80-100词）
- 主题句
- 解释说明
- 举例论证
- 小结

4. 结尾段（30-40词）
- 总结观点
- 重申立场

三、高分模板

【观点类模板】
开头段：
In recent years, the issue of [话题] has sparked heated debate. Some people argue that [观点A], while others believe [观点B]. In my opinion, I agree/disagree with this view for the following reasons.

主体段1：
First and foremost, [论点1]. This is because [解释]. For example, [举例]. Therefore, [小结].

主体段2：
Furthermore, [论点2]. Research has shown that [证据]. A case in point is that [举例]. Consequently, [小结].

结尾段：
In conclusion, I firmly believe that [重申观点]. The reasons mentioned above clearly demonstrate that [总结].

【讨论类模板】
开头段：
[话题] has become a subject of intense discussion. Some people advocate [观点A], while others support [观点B]. This essay will discuss both perspectives before presenting my own opinion.

主体段1：
On the one hand, there are valid reasons for [观点A]. Firstly, [论点]. Moreover, [补充论点].

主体段2：
On the other hand, [观点B] also has its merits. [论点]. Additionally, [补充论点].

结尾段：
In my view, while both sides have their points, I tend to favor [我的观点]. A balanced approach considering both perspectives would be ideal.

四、高分句型
1. It is widely acknowledged that...
2. There is no denying that...
3. From my perspective, ...
4. It is worth noting that...
5. A case in point is...
6. This can be attributed to...
7. Consequently/Therefore/As a result...
8. In conclusion/To sum up...

五、写作注意事项
1. 确保观点明确，论证充分
2. 使用连接词使文章连贯
3. 避免语法和拼写错误
4. 控制时间，留出检查时间
""",
        "exam_type": ExamType.IELTS,
        "question_type": "写作",
    },
    {
        "title": "雅思口语高分技巧与话题素材",
        "content": """
雅思口语高分技巧与话题素材

一、考试结构
Part 1（4-5分钟）：日常话题问答
- 家乡、工作/学习、爱好等
- 每题回答2-3句话

Part 2（3-4分钟）：个人陈述
- 1分钟准备
- 2分钟陈述
- 话题卡提示

Part 3（4-5分钟）：深入讨论
- 与Part 2相关的话题
- 抽象问题讨论
- 每题回答4-5句话

二、评分标准
1. 流利度与连贯性（Fluency & Coherence）
2. 词汇资源（Lexical Resource）
3. 语法多样性（Grammatical Range）
4. 发音（Pronunciation）

三、Part 1 高频话题与回答模板

1. 家乡（Hometown）
Q: Where is your hometown?
A: My hometown is [城市名], which is located in [省份/地区]. It's a [形容词] city known for [特色].

Q: What do you like about your hometown?
A: What I love most about my hometown is [原因]. For instance, [举例].

2. 工作/学习（Work/Study）
Q: Do you work or are you a student?
A: I'm currently a [身份] at [学校/公司]. I [描述工作/学习内容].

Q: What do you enjoy about your work/study?
A: The most enjoyable aspect is [原因]. It allows me to [好处].

3. 爱好（Hobbies）
Q: What do you do in your free time?
A: In my spare time, I enjoy [爱好]. It helps me [好处] and is a great way to [目的].

四、Part 2 话题卡模板

【人物类】
Describe a person who has influenced you.
You should say:
- who this person is
- how you know this person
- what this person does
- and explain how this person has influenced you.

模板：
I'd like to talk about [人物], who is [身份]. I first met him/her [时间/地点]. He/she is a [形容词] person who [特点]. What impresses me most is [原因]. He/she has influenced me by [影响].

【地点类】
Describe a place you would like to visit.
模板：
The place I'd love to visit is [地点], which is located in [位置]. It's famous for [特色]. I learned about this place from [来源]. I want to visit because [原因].

【事件类】
Describe a memorable event in your life.
模板：
One of the most memorable events in my life was [事件]. It happened [时间] when I was [背景]. During this event, [过程]. What made it memorable was [原因].

五、Part 3 讨论技巧
1. 观点+原因+例子
2. 使用连接词：Firstly, Moreover, However, In addition
3. 多角度分析：个人、社会、政府层面
4. 适当使用高级词汇和复杂句型

六、口语提分要点
1. 保持流利，避免长时间停顿
2. 使用多样化的词汇和句型
3. 发音清晰，语调自然
4. 回答要有逻辑，内容充实
5. 与考官保持眼神交流
""",
        "exam_type": ExamType.IELTS,
        "question_type": "口语",
    },
]


# 托福知识
TOEFL_KNOWLEDGE = [
    {
        "title": "托福考试全面解析与备考策略",
        "content": """
托福考试全面解析与备考策略

一、考试结构
阅读（Reading）：54-72分钟，30-40题
听力（Listening）：41-57分钟，28-39题
口语（Speaking）：17分钟，4道题
写作（Writing）：50分钟，2道题

二、评分标准
总分：0-120分
各科：0-30分

三、备考时间规划
基础阶段（1-2个月）：
- 背诵托福核心词汇（8000-10000词）
- 熟悉考试题型
- 练习基础听力和阅读

强化阶段（2-3个月）：
- 分项练习各科题型
- 刷TPO真题
- 总结解题技巧

冲刺阶段（1个月）：
- 模拟考试训练
- 查漏补缺
- 调整考试状态

四、各科备考要点

阅读：
- 快速阅读和精读结合
- 掌握各类题型解题技巧
- 积累学术词汇

听力：
- 精听和泛听结合
- 学会做笔记
- 熟悉校园场景和学术讲座

口语：
- 准备常用话题素材
- 练习流利度和连贯性
- 录音自测

写作：
- 掌握文章结构
- 积累高级词汇和句型
- 多练习打字速度

五、目标分数参考
80分：大多数学校最低要求
90分：中等学校入学要求
100分：优秀学校入学要求
110分以上：顶尖名校要求
""",
        "exam_type": ExamType.TOEFL,
        "question_type": "备考规划",
    },
]


async def update_knowledge_base():
    """更新知识库"""
    print("=" * 60)
    print("EduRAG 知识库更新 - 2025最新考研/雅思/托福知识")
    print("=" * 60)

    kb_service = KnowledgeBaseService()
    await kb_service.retriever.initialize()

    print(f"\n当前知识库文档数: {kb_service.get_stats()['total_chunks']}")

    # 添加考研知识
    print("\n[1] 添加考研英语知识...")
    results = await kb_service.add_documents_batch(KAOYAN_KNOWLEDGE)
    success = sum(1 for r in results if r.get("status") == "success")
    print(f"    添加完成: {success}/{len(KAOYAN_KNOWLEDGE)} 篇")

    # 添加雅思知识
    print("\n[2] 添加雅思知识...")
    results = await kb_service.add_documents_batch(IELTS_KNOWLEDGE)
    success = sum(1 for r in results if r.get("status") == "success")
    print(f"    添加完成: {success}/{len(IELTS_KNOWLEDGE)} 篇")

    # 添加托福知识
    print("\n[3] 添加托福知识...")
    results = await kb_service.add_documents_batch(TOEFL_KNOWLEDGE)
    success = sum(1 for r in results if r.get("status") == "success")
    print(f"    添加完成: {success}/{len(TOEFL_KNOWLEDGE)} 篇")

    print(f"\n更新后知识库文档数: {kb_service.get_stats()['total_chunks']}")

    # 测试搜索
    print("\n" + "=" * 60)
    print("测试知识库搜索")
    print("=" * 60)

    test_queries = [
        "2025考研英语怎么备考",
        "雅思听力技巧",
        "考研阅读理解题型",
        "雅思写作模板",
        "托福考试结构",
    ]

    for query in test_queries:
        results = await kb_service.search(query, top_k=2)
        print(f"\n查询: {query}")
        for r in results[:1]:
            print(f"  → [{r['id'][:8]}] {r['content'][:80]}...")

    print("\n" + "=" * 60)
    print("知识库更新完成!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(update_knowledge_base())
