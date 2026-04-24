"""
添加学习资料到知识库
考研英语、雅思备考资料
"""
import asyncio
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.services.knowledge_base import KnowledgeBaseService
from src.models.document import ExamType


# 考研英语资料
KAOYAN_DOCUMENTS = [
    {
        "title": "考研英语阅读理解解题技巧",
        "content": """
考研英语阅读理解解题技巧

一、主旨大意题解题方法
1. 关注文章首段和各段首句，这些往往是文章主旨所在
2. 注意转折词后的内容，如however, but, yet等
3. 排除细节选项，选择概括性强的选项
4. 主旨题答案通常具有抽象性、概括性

二、细节题解题方法
1. 根据题干关键词定位到原文具体段落
2. 仔细阅读定位句及其前后句
3. 注意同义替换，答案往往是原文的同义改写
4. 警惕"偷换概念"、"无中生有"等干扰项

三、推理判断题解题方法
1. 推理题不能过度推理，要基于原文
2. 注意推理的合理性和逻辑性
3. 区分"必然推理"和"可能推理"
4. 答案应该是最合理的推断，而非唯一答案

四、词义猜测题解题方法
1. 利用上下文线索猜测词义
2. 注意定义句、解释句
3. 关注同义词、反义词线索
4. 利用构词法知识猜测词义

五、态度观点题解题方法
1. 关注形容词、副词等感情色彩词
2. 注意转折词后的态度表达
3. 区分作者态度和文中人物态度
4. 常见态度词：positive, negative, neutral, critical, supportive等

六、长难句分析方法
1. 找主干：主语+谓语+宾语
2. 识别修饰成分：定语从句、状语从句、非谓语动词
3. 层层剥茧，先理解主干，再理解修饰
4. 注意特殊句式：倒装、强调、省略等

七、做题顺序建议
1. 先读题干，了解题目类型和关键词
2. 带着问题阅读文章，定位关键信息
3. 仔细分析选项，排除干扰项
4. 检查答案，确保逻辑自洽
""",
        "source": "考研英语备考指南",
        "exam_type": ExamType.KAOYAN,
        "question_type": "阅读理解",
    },
    {
        "title": "考研英语写作高分技巧",
        "content": """
考研英语写作高分技巧

一、小作文（应用文）写作要点
1. 格式正确：书信、通知、简历等各有固定格式
2. 开头点明目的，结尾表达期待
3. 语言简洁，信息完整
4. 常用句型积累：
   - I am writing to inquire about...
   - I would appreciate it if you could...
   - Looking forward to your reply.

二、大作文（议论文）写作框架
1. 三段式结构：
   - 第一段：描述图画/图表，引出话题
   - 第二段：分析原因，展开论述
   - 第三段：提出建议，升华主题

2. 常用开头句型：
   - As is vividly depicted in the cartoon...
   - The chart clearly shows that...
   - What a thought-provoking picture!

3. 常用论证方法：
   - 举例论证：For example, For instance
   - 因果分析：The reason is that... This leads to...
   - 对比论证：On the contrary, In contrast
   - 引用论证：As the saying goes...

三、高分词汇替换
- good → excellent, outstanding, superb
- bad → harmful, detrimental, negative
- important → significant, crucial, vital
- think → believe, argue, maintain
- help → assist, aid, facilitate

四、常见语法结构
1. 强调句：It is... that...
2. 倒装句：Only in this way can we...
3. 非谓语动词：Having done..., To do...
4. 定语从句：which, who, that
5. 状语从句：Although..., If..., Unless...

五、写作注意事项
1. 字迹工整，卷面整洁
2. 字数达标：小作文100词左右，大作文160-200词
3. 避免语法错误，尤其是主谓一致、时态
4. 使用过渡词，保证文章连贯
""",
        "source": "考研英语写作指南",
        "exam_type": ExamType.KAOYAN,
        "question_type": "写作",
    },
    {
        "title": "考研英语翻译技巧",
        "content": """
考研英语翻译技巧

一、翻译基本原则
1. 忠实原文：准确传达原文信息
2. 通顺译文：符合中文表达习惯
3. 直译与意译结合：能直译则直译，难直译则意译

二、长句翻译方法
1. 顺译法：按原文顺序翻译
2. 逆译法：调整语序，先译后面
3. 分译法：将长句拆分为几个短句
4. 合译法：将几个短句合并为一句

三、定语从句翻译
1. 前置法：将定语放在被修饰词前
   例：the book which I bought → 我买的那本书
2. 后置法：将定语译为独立分句
   例：He has a son who is a doctor. → 他有一个儿子，是个医生。
3. 融合法：将主句和从句融合
   例：There is a man who wants to see you. → 有人要见你。

四、被动语态翻译
1. 译为主动句：The problem was solved. → 问题解决了。
2. 译为无主句：It is suggested that... → 建议...
3. 保留被动：用"被、由、受"等

五、常见句型翻译
1. It is + adj + that... → ...是...的
2. It is + adj + for sb to do... → 对某人来说做某事是...的
3. There is no doubt that... → 毫无疑问...
4. It goes without saying that... → 不言而喻...

六、翻译评分要点
1. 关键词翻译准确（每词0.5分）
2. 句子结构正确
3. 整体通顺流畅
4. 允许一定的灵活处理
""",
        "source": "考研英语翻译指南",
        "exam_type": ExamType.KAOYAN,
        "question_type": "翻译",
    },
    {
        "title": "考研英语完形填空技巧",
        "content": """
考研英语完形填空解题技巧

一、解题步骤
1. 通读全文，把握主旨
2. 逐题分析，先易后难
3. 复查验证，确保连贯

二、解题方法
1. 语境分析法：根据上下文逻辑推断
2. 词义辨析法：区分近义词的细微差别
3. 固定搭配法：掌握常见短语搭配
4. 语法分析法：根据语法结构判断

三、常见逻辑关系词
1. 并列关系：and, or, as well as
2. 转折关系：but, however, yet, although
3. 因果关系：because, so, therefore, thus
4. 递进关系：moreover, furthermore, besides
5. 解释关系：that is, in other words, namely
6. 举例关系：for example, for instance, such as

四、高频词汇搭配
1. 动词+介词：
   - account for 解释
   - rely on 依赖
   - result in 导致
   - contribute to 贡献

2. 形容词+介词：
   - be responsible for 对...负责
   - be capable of 能够
   - be dependent on 依赖于

3. 名词+介词：
   - approach to ...的方法
   - solution to ...的解决方案
   - influence on 对...的影响

五、解题注意事项
1. 不要只看单句，要联系上下文
2. 注意文章的连贯性和一致性
3. 利用排除法，缩小选择范围
4. 时间控制在15-20分钟
""",
        "source": "考研英语完形填空指南",
        "exam_type": ExamType.KAOYAN,
        "question_type": "完形填空",
    },
    {
        "title": "考研英语语法重点知识",
        "content": """
考研英语语法重点知识

一、虚拟语气
1. if条件句虚拟：
   - 与现在相反：If I were you, I would...
   - 与过去相反：If I had known, I would have...
   - 与将来相反：If it should rain, we would...

2. wish后的虚拟：
   - I wish I knew... (与现在相反)
   - I wish I had known... (与过去相反)

3. suggest, demand, order等后的虚拟：
   - I suggest that he (should) study harder.
   - It is suggested that... (should) do...

二、定语从句
1. 限制性定语从句：修饰先行词，不可缺少
2. 非限制性定语从句：补充说明，用逗号隔开
3. 关系词选择：
   - 先行词是人：who, whom, whose
   - 先行词是物：which, whose
   - 先行词是时间：when
   - 先行词是地点：where

三、非谓语动词
1. 不定式(to do)：表目的、将来
2. 动名词(doing)：表习惯、一般性
3. 分词：
   - 现在分词(doing)：表主动、进行
   - 过去分词(done)：表被动、完成

四、倒装句
1. 全部倒装：There be句型
2. 部分倒装：
   - Only in this way can we...
   - Not until... did he...
   - Hardly had he... when...

五、强调句
- It is/was + 被强调部分 + that/who + 其他
- It was Tom who broke the window.

六、主谓一致
1. 就近原则：There be, either...or...
2. 就远原则：together with, as well as
3. 集合名词：family, team等视语境而定

七、时态重点
1. 现在完成时：have/has done，强调对现在的影响
2. 过去完成时：had done，过去的过去
3. 将来完成时：will have done，将来某时已完成
""",
        "source": "考研英语语法总结",
        "exam_type": ExamType.KAOYAN,
        "question_type": "语法",
    },
    {
        "title": "考研英语词汇记忆方法",
        "content": """
考研英语词汇记忆方法

一、考研英语词汇要求
- 英语一：5500词
- 英语二：5500词（但难度较低）
- 核心词汇约3000词

二、高效记忆方法
1. 词根词缀法：
   - 前缀：un-(不), re-(再), pre-(前)
   - 后缀：-tion(名词), -able(形容词), -ly(副词)
   - 例：unhappy, rewrite, prediction

2. 联想记忆法：
   - 形近词：adapt/adopt, affect/effect
   - 音近词：principal/principle
   - 义近词：look/see/watch

3. 语境记忆法：
   - 在句子中记忆单词
   - 通过阅读巩固词汇
   - 注意一词多义

4. 分类记忆法：
   - 按主题分类：教育类、经济类、科技类
   - 按词性分类：动词、形容词、名词

三、高频词汇分类
1. 态度评价类：
   positive, negative, neutral, critical, supportive, skeptical

2. 因果关系类：
   cause, result, lead to, contribute to, result from

3. 观点表达类：
   argue, claim, maintain, assert, believe, suggest

4. 程度强调类：
   extremely, highly, increasingly, significantly

四、易混淆词汇
1. arise/rise/raise：
   - arise 不及物，表"出现"
   - rise 不及物，表"上升"
   - raise 及物，表"举起"

2. affect/effect：
   - affect 动词，"影响"
   - effect 名词，"效果"

3. adapt/adopt：
   - adapt "适应"
   - adopt "采用"

五、词汇复习建议
1. 每天背诵50-100词
2. 及时复习，遵循遗忘曲线
3. 在阅读中巩固词汇
4. 建立个人错词本
""",
        "source": "考研英语词汇指南",
        "exam_type": ExamType.KAOYAN,
        "question_type": "词汇",
    },
]


# 雅思备考资料
IELTS_DOCUMENTS = [
    {
        "title": "雅思听力高分技巧",
        "content": """
雅思听力高分技巧

一、雅思听力概述
- 时长：30分钟+10分钟誊写
- 题型：填空、选择、配对、地图
- 分值：每题1分，共40题

二、听力做题步骤
1. 读题时间利用：
   - 快速浏览题目，圈出关键词
   - 预测答案类型（数字、地点、人名等）
   - 注意字数限制

2. 听音技巧：
   - 注意路标词（firstly, however, finally）
   - 捕捉重读和停顿
   - 警惕同义替换

3. 答题策略：
   - 不要纠结错过的题目
   - 合理猜测，不要留空
   - 注意拼写和语法

三、各Section特点
1. Section 1：日常对话
   - 预订、咨询、个人信息
   - 注意数字、拼写、日期

2. Section 2：独白介绍
   - 旅游、设施介绍
   - 注意地图题、配对题

3. Section 3：学术讨论
   - 师生讨论、小组讨论
   - 注意观点态度、同意不同意

4. Section 4：学术讲座
   - 最难部分，专注听
   - 注意讲座结构、路标词

四、常见陷阱
1. 信息修正：先说一个，再改口
2. 干扰信息：多个类似答案
3. 同义替换：听到的词和卷面不同
4. 答案顺序：可能乱序出现

五、备考建议
1. 每天精听30分钟
2. 积累场景词汇
3. 练习速记能力
4. 熟悉英式发音
""",
        "source": "雅思听力备考指南",
        "exam_type": ExamType.IELTS,
        "question_type": "听力",
    },
    {
        "title": "雅思阅读高分技巧",
        "content": """
雅思阅读高分技巧

一、雅思阅读概述
- 时长：60分钟
- 篇幅：3篇文章，约2000-2750词
- 题型：填空、选择、判断、配对、标题匹配

二、核心解题技巧
1. 略读法（Skimming）：
   - 快速浏览标题、首段、各段首句
   - 把握文章主旨和结构
   - 时间控制在2-3分钟

2. 寻读法（Scanning）：
   - 带着问题找答案
   - 利用关键词定位
   - 注意同义替换

3. 精读法：
   - 仔细阅读定位段落
   - 理解句子逻辑关系
   - 准确理解答案

三、各题型技巧
1. 填空题：
   - 注意字数限制
   - 语法要正确
   - 从原文直接找答案

2. 判断题（T/F/NG）：
   - True：与原文一致
   - False：与原文矛盾
   - Not Given：原文未提及

3. 配对题：
   - 先读选项，再看文章
   - 注意段落首尾句
   - 利用关键词定位

4. 标题匹配题：
   - 找段落主旨句
   - 注意段落逻辑
   - 排除细节选项

四、时间分配
- Passage 1：15-17分钟
- Passage 2：18-20分钟
- Passage 3：20-23分钟
- 检查：5分钟

五、常见错误
1. 定位不准，浪费时间
2. 过度推理，选Not Given为False
3. 忽视字数限制
4. 拼写错误
""",
        "source": "雅思阅读备考指南",
        "exam_type": ExamType.IELTS,
        "question_type": "阅读",
    },
    {
        "title": "雅思写作高分技巧",
        "content": """
雅思写作高分技巧

一、雅思写作概述
- 时长：60分钟
- Task 1：小作文，150词以上，建议20分钟
- Task 2：大作文，250词以上，建议40分钟

二、Task 1 小作文（图表写作）
1. 图表类型：
   - 线图：趋势变化
   - 柱图：比较数据
   - 饼图：比例分布
   - 表格：数据对比
   - 流程图：步骤描述
   - 地图：位置变化

2. 写作结构：
   - 开头：改写题目，说明图表内容
   - 主体：描述主要趋势和特点
   - 结尾：总结主要发现

3. 高分句型：
   - There was a significant increase in...
   - The figure rose from... to...
   - Compared with..., ... experienced a slight decrease.
   - The most noticeable change was...

三、Task 2 大作文（议论文）
1. 文章结构：
   - 开头：引入话题，表明立场
   - 主体：2-3段论证
   - 结尾：总结观点，提出建议

2. 论证方法：
   - 举例论证：For example, For instance
   - 因果论证：This leads to..., As a result
   - 对比论证：On the other hand, However
   - 让步论证：Although..., Admittedly...

3. 高分词汇：
   - 观点表达：I firmly believe, In my opinion
   - 连接词：Furthermore, Moreover, Nevertheless
   - 总结词：In conclusion, To sum up

四、评分标准
1. Task Response：任务回应
2. Coherence & Cohesion：连贯与衔接
3. Lexical Resource：词汇资源
4. Grammar：语法准确性

五、备考建议
1. 积累话题词汇
2. 练习限时写作
3. 熟悉各类图表
4. 多写多改，请人批改
""",
        "source": "雅思写作备考指南",
        "exam_type": ExamType.IELTS,
        "question_type": "写作",
    },
    {
        "title": "雅思口语高分技巧",
        "content": """
雅思口语高分技巧

一、雅思口语概述
- 时长：11-14分钟
- Part 1：日常话题，4-5分钟
- Part 2：个人陈述，3-4分钟
- Part 3：深入讨论，4-5分钟

二、Part 1 技巧
1. 常见话题：
   - 家乡、工作/学习、家庭
   - 爱好、天气、食物
   - 交通、购物、媒体

2. 回答策略：
   - 直接回答+原因+例子
   - 不要只回答Yes/No
   - 回答长度：2-3句

3. 高分句型：
   - I'm currently working as a...
   - I've been interested in... since...
   - There are several reasons why I like...

三、Part 2 技巧
1. 准备时间：1分钟
2. 陈述时间：1-2分钟
3. 利用笔记：
   - 写关键词，不要写句子
   - 按照问题顺序组织

4. 常见话题：
   - 人物：家人、朋友、名人
   - 地点：家乡、旅游地、建筑
   - 物品：礼物、电子产品
   - 事件：节日、经历

5. 高分策略：
   - 使用过去时态讲故事
   - 加入细节和感受
   - 使用连接词

四、Part 3 技巧
1. 问题特点：
   - 抽象、深入
   - 需要分析、比较
   - 可能追问

2. 回答策略：
   - 观点+原因+例子
   - 多角度分析
   - 使用高级词汇

3. 高分句型：
   - From my perspective, I think...
   - It depends on different situations.
   - Compared with the past, nowadays...

五、评分标准
1. Fluency：流利度
2. Lexical Resource：词汇
3. Grammar：语法
4. Pronunciation：发音

六、备考建议
1. 每天练习口语
2. 录音自查
3. 积累话题词汇
4. 模拟考试练习
""",
        "source": "雅思口语备考指南",
        "exam_type": ExamType.IELTS,
        "question_type": "口语",
    },
    {
        "title": "雅思词汇积累方法",
        "content": """
雅思词汇积累方法

一、雅思词汇要求
- 目标6分：5000-6000词
- 目标7分：7000-8000词
- 目标8分：10000词以上

二、高频话题词汇
1. 教育类：
   - curriculum 课程设置
   - compulsory 必修的
   - academic 学术的
   - qualification 资格

2. 科技类：
   - innovation 创新
   - breakthrough 突破
   - artificial intelligence 人工智能
   - automation 自动化

3. 环境类：
   - sustainability 可持续性
   - renewable energy 可再生能源
   - carbon footprint 碳足迹
   - global warming 全球变暖

4. 社会类：
   - urbanization 城市化
   - demographic 人口统计的
   - infrastructure 基础设施
   - standard of living 生活水平

5. 健康类：
   - chronic disease 慢性病
   - mental health 心理健康
   - lifestyle-related 与生活方式相关的
   - preventive 预防性的

三、词汇学习方法
1. 语境学习：
   - 在句子中理解词义
   - 注意搭配和用法
   - 通过阅读积累

2. 词根词缀：
   - -tion/-sion 名词后缀
   - -able/-ible 形容词后缀
   - un-/in-/im- 否定前缀

3. 同义替换：
   - important = significant = crucial
   - think = believe = argue
   - problem = issue = challenge

四、写作口语词汇升级
1. 基础词 → 高级词：
   - good → excellent, outstanding
   - bad → detrimental, harmful
   - big → significant, substantial
   - use → utilize, employ

2. 动词短语 → 单个动词：
   - look into → investigate
   - think about → consider
   - put up with → tolerate

五、备考建议
1. 按话题分类记忆
2. 每天学习30-50词
3. 在写作口语中应用
4. 定期复习巩固
""",
        "source": "雅思词汇指南",
        "exam_type": ExamType.IELTS,
        "question_type": "词汇",
    },
    {
        "title": "雅思备考时间规划",
        "content": """
雅思备考时间规划

一、备考周期建议
- 基础较好：2-3个月
- 基础一般：4-6个月
- 基础薄弱：6个月以上

二、分阶段备考计划
1. 基础阶段（1-2个月）：
   - 词汇：每天50-100词
   - 语法：重点语法复习
   - 听力：精听练习，熟悉题型
   - 阅读：练习快速阅读

2. 强化阶段（1-2个月）：
   - 听力：整套练习，提高速度
   - 阅读：掌握各题型技巧
   - 写作：积累素材，练习写作
   - 口语：话题准备，录音练习

3. 冲刺阶段（1个月）：
   - 模考：每周2-3次完整模考
   - 写作：限时写作，请人批改
   - 口语：模拟考试，克服紧张
   - 查漏补缺，针对弱项训练

三、每日学习安排（建议）
- 上午：听力+阅读（2小时）
- 下午：写作+口语（1.5小时）
- 晚上：词汇+复习（1小时）

四、各科时间分配
- 听力：25%
- 阅读：25%
- 写作：25%
- 口语：25%

五、备考资源推荐
1. 官方资源：
   - Cambridge IELTS 4-18
   - 官方指南OG

2. 在线资源：
   - BBC Learning English
   - IELTS官网
   - 各类雅思APP

六、考前准备
1. 熟悉考试流程
2. 准备考试用品
3. 调整作息时间
4. 保持良好心态
""",
        "source": "雅思备考规划",
        "exam_type": ExamType.IELTS,
        "question_type": "备考规划",
    },
]


async def main():
    """主函数"""
    print("=" * 60)
    print("开始添加学习资料到知识库")
    print("=" * 60)

    # 初始化知识库服务
    kb_service = KnowledgeBaseService()
    await kb_service.retriever.initialize()

    # 添加考研资料
    print("\n[考研] 添加考研英语资料...")
    kaoyan_results = await kb_service.add_documents_batch(KAOYAN_DOCUMENTS)
    print(f"考研资料添加完成：{len(kaoyan_results)} 篇")

    # 添加雅思资料
    print("\n[雅思] 添加雅思备考资料...")
    ielts_results = await kb_service.add_documents_batch(IELTS_DOCUMENTS)
    print(f"雅思资料添加完成：{len(ielts_results)} 篇")

    # 统计信息
    stats = kb_service.get_stats()
    print("\n" + "=" * 60)
    print("知识库统计：")
    print(f"  总块数：{stats['total_chunks']}")
    print("=" * 60)

    # 测试搜索
    print("\n[测试] 测试搜索功能...")
    test_queries = [
        "考研阅读怎么提高",
        "雅思听力技巧",
        "虚拟语气怎么用",
        "雅思写作高分",
    ]

    for query in test_queries:
        results = await kb_service.search(query, top_k=2)
        print(f"\n查询：{query}")
        for i, r in enumerate(results, 1):
            print(f"  {i}. [{r['metadata'].get('title', '未知')}] 分数: {r['score']:.3f}")

    print("\n[完成] 学习资料添加完成！")


if __name__ == "__main__":
    asyncio.run(main())
