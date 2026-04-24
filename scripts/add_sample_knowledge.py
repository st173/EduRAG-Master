"""
添加示例知识库数据
考研英语、托福、雅思备考资料
"""
import asyncio
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from src.services.knowledge_base import KnowledgeBaseService
from src.models.document import ExamType


# 示例知识库数据
SAMPLE_KNOWLEDGE = [
    # ========== 考研英语 ==========
    {
        "title": "考研英语阅读理解解题技巧",
        "content": """
考研英语阅读理解是考研英语中最重要的题型之一，占总分的40%。以下是解题技巧：

一、先看题目，后读文章
在阅读文章之前，先浏览所有题目，了解文章的主题和问题类型。这样可以在阅读时有针对性地寻找答案。

二、抓住文章主旨
每篇文章都有中心思想，通常出现在首段或末段。理解主旨有助于回答主旨题和推断题。

三、定位关键信息
根据题目中的关键词，在文章中定位相关段落和句子。注意同义替换和词性变化。

四、排除干扰选项
错误选项通常有以下特点：
1. 偷换概念：将文章中的概念进行替换
2. 以偏概全：将部分信息当作整体信息
3. 无中生有：选项内容在文章中找不到依据
4. 因果倒置：颠倒文章中的因果关系

五、注意转折词
转折词（but, however, yet, although）后面的内容往往是考点。

六、理解长难句
考研英语中常有复杂的长难句，要学会分析句子结构，抓住主干，理解修饰成分。
""",
        "source": "考研英语备考指南",
        "exam_type": ExamType.KAOYAN,
        "year": 2024,
        "question_type": "阅读理解",
    },
    {
        "title": "考研英语翻译技巧",
        "content": """
考研英语翻译题要求考生将英语句子翻译成汉语，考查语言转换能力。

一、直译与意译结合
翻译时要根据具体情况选择直译或意译：
- 直译：保持原文的句式结构和用词
- 意译：传达原文的意思，不拘泥于形式

二、处理长难句
1. 分析句子结构，找出主干
2. 确定修饰成分与被修饰成分的关系
3. 按照汉语习惯调整语序

三、常见翻译技巧
1. 增译法：增加必要的词语使译文通顺
2. 减译法：省略不必要的词语
3. 词类转换：将名词译为动词等
4. 语态转换：被动语态译为主动语态

四、注意专有名词
人名、地名、机构名等专有名词要准确翻译，平时要注意积累。

五、保持语言流畅
译文要符合汉语表达习惯，避免翻译腔。
""",
        "source": "考研英语备考指南",
        "exam_type": ExamType.KAOYAN,
        "year": 2024,
        "question_type": "翻译",
    },
    {
        "title": "虚拟语气详解",
        "content": """
虚拟语气是英语语法中的重要内容，表示说话人的主观愿望、假设或建议。

一、if条件句中的虚拟语气

1. 与现在事实相反
结构：if + 主语 + 过去式，主语 + would/could/should/might + 动词原形
例句：If I were you, I would accept the offer.

2. 与过去事实相反
结构：if + 主语 + had + 过去分词，主语 + would/could/should/might + have + 过去分词
例句：If I had known the truth, I would have told you.

3. 与将来事实相反
结构：if + 主语 + should/were to + 动词原形，主语 + would + 动词原形
例句：If it should rain tomorrow, we would cancel the trip.

二、wish后的虚拟语气
- 与现在相反：wish + 过去式
- 与过去相反：wish + had + 过去分词
例句：I wish I were a bird. / I wish I had studied harder.

三、建议类虚拟语气
在suggest, recommend, demand, insist等词后的从句中，谓语用(should) + 动词原形
例句：I suggest that he (should) go there immediately.

四、常见考点
1. if的省略：Had I known... / Were I you...
2. but for / without 引导的含蓄虚拟
3. as if / as though 引导的虚拟语气
""",
        "source": "英语语法大全",
        "exam_type": ExamType.KAOYAN,
        "question_type": "语法",
    },
    {
        "title": "定语从句详解",
        "content": """
定语从句是修饰名词或代词的从句，在考研英语中出现频率很高。

一、定语从句的类型

1. 限制性定语从句
对先行词起限定作用，不可缺少。
例句：The man who is speaking is my teacher.

2. 非限制性定语从句
对先行词起补充说明作用，用逗号隔开。
例句：My father, who is a doctor, works in this hospital.

二、关系代词的用法
- who：指人，作主语
- whom：指人，作宾语
- whose：指人或物，作定语
- which：指物
- that：指人或物

三、关系副词的用法
- when：表示时间
- where：表示地点
- why：表示原因

四、注意事项
1. 介词 + which/whom 结构
例句：The house in which I live is old.

2. that和which的区别
- 介词后不用that
- 非限制性定语从句不用that
- 先行词被最高级修饰时常用that

3. as引导的定语从句
常用于固定搭配：such...as, the same...as
""",
        "source": "英语语法大全",
        "exam_type": ExamType.KAOYAN,
        "question_type": "语法",
    },

    # ========== 托福 ==========
    {
        "title": "托福听力笔记技巧",
        "content": """
托福听力是很多考生的难点，做好笔记是提高听力成绩的关键。

一、笔记原则
1. 不要试图记下所有内容
2. 重点记录关键信息：时间、地点、人物、事件
3. 使用缩写和符号提高效率

二、常见缩写符号
- →：导致、发展
- ↑：增加、上升
- ↓：减少、下降
- ≠：不同、相反
- ∵：因为
- ∴：所以
- ex：例如
- imp：重要
- prob：问题

三、听力结构分析
托福听力通常有以下结构：
1. 开头：引入话题
2. 中间：展开论述，可能有转折
3. 结尾：总结或展望

四、抓住信号词
- 转折：but, however, although
- 递进：furthermore, moreover
- 举例：for example, for instance
- 总结：in conclusion, to sum up

五、练习方法
1. 听写练习：逐句听写
2. 跟读练习：模仿语音语调
3. 笔记练习：边听边记
""",
        "source": "托福备考指南",
        "exam_type": ExamType.TOEFL,
        "question_type": "听力",
    },
    {
        "title": "托福独立写作模板",
        "content": """
托福独立写作要求30分钟内完成300词以上的文章。

一、文章结构
开头段（1段）+ 中间段（2-3段）+ 结尾段（1段）

二、开头段模板
When it comes to the issue of [话题], different people hold different views. Some people believe that [观点A], while others argue that [观点B]. As far as I am concerned, I agree with the former/latter opinion for the following reasons.

三、中间段模板
First and foremost, [论点1]. To be specific, [具体解释]. For example, [举例说明]. Therefore, [小结].

In addition, [论点2]. It is widely acknowledged that [普遍认知]. A case in point is that [举例]. Thus, [小结].

Last but not least, [论点3]. Research has shown that [研究结果]. This clearly indicates that [结论].

四、结尾段模板
In conclusion, considering all the factors mentioned above, I firmly believe that [重申观点]. Although [让步], the advantages of [我的观点] outweigh its disadvantages.

五、常用连接词
- 表递进：furthermore, moreover, in addition
- 表转折：however, nevertheless, on the contrary
- 表因果：therefore, thus, consequently
- 表总结：in conclusion, to sum up, all in all
""",
        "source": "托福备考指南",
        "exam_type": ExamType.TOEFL,
        "question_type": "写作",
    },

    # ========== 雅思 ==========
    {
        "title": "雅思口语Part 1常见话题",
        "content": """
雅思口语Part 1是日常话题问答，持续4-5分钟。

一、常见话题分类

1. 个人信息
- Name: What's your name? Does your name have any special meaning?
- Hometown: Where are you from? What do you like about your hometown?
- Work/Study: Do you work or study? What's your major?

2. 日常生活
- Daily routine: What's your daily routine like?
- Food: What's your favorite food? Do you like cooking?
- Transport: How do you usually travel?

3. 兴趣爱好
- Hobbies: What do you like to do in your free time?
- Sports: Do you like sports? What's your favorite sport?
- Music: What kind of music do you like?

二、回答技巧
1. 扩展回答：不要只回答Yes或No
2. 给出理由：解释为什么
3. 举例说明：用具体例子支持观点

三、高分句型
- I'm really into... because...
- What I like most about... is that...
- I would say that... mainly because...
- It depends on... but generally...

四、注意事项
1. 保持自然流畅
2. 不要背诵答案
3. 注意时态和语法
4. 适当使用连接词
""",
        "source": "雅思口语高分指南",
        "exam_type": ExamType.IELTS,
        "question_type": "口语",
    },
    {
        "title": "雅思写作Task 2评分标准",
        "content": """
雅思写作Task 2的评分基于四个标准，每个标准占25%。

一、任务回应（Task Response）
- 完全回应题目要求
- 观点清晰明确
- 论证充分有力
- 避免跑题或遗漏要点

二、连贯与衔接（Coherence and Cohesion）
- 文章结构清晰
- 段落划分合理
- 使用连接词
- 逻辑流畅

常用连接词：
- 表顺序：First, Second, Finally
- 表转折：However, On the other hand
- 表因果：Therefore, As a result
- 表举例：For example, For instance

三、词汇资源（Lexical Resource）
- 词汇丰富多样
- 用词准确恰当
- 避免重复使用简单词汇
- 正确使用词组和搭配

高分词汇示例：
- important → crucial, vital, significant
- think → believe, argue, maintain
- good → beneficial, advantageous
- bad → detrimental, harmful

四、语法多样性（Grammatical Range and Accuracy）
- 句式多样：简单句、复合句、并列句
- 正确使用时态
- 避免语法错误
- 使用高级语法结构

高分语法结构：
- 定语从句
- 状语从句
- 非谓语动词
- 被动语态
""",
        "source": "雅思写作高分指南",
        "exam_type": ExamType.IELTS,
        "question_type": "写作",
    },

    # ========== 词汇 ==========
    {
        "title": "考研英语高频词汇：阅读理解",
        "content": """
考研英语阅读理解中常见的高频词汇：

一、态度类词汇
- positive 肯定的，积极的
- negative 否定的，消极的
- neutral 中立的
- critical 批评的
- favorable 赞成的
- skeptical 怀疑的
- objective 客观的
- subjective 主观的

二、论证类词汇
- argue 论证，争辩
- claim 声称，主张
- demonstrate 证明，论证
- illustrate 说明，阐明
- prove 证明
- refute 反驳
- support 支持
- undermine 削弱

三、因果类词汇
- cause 导致
- result in 导致
- result from 由...导致
- contribute to 促成
- lead to 导致
- give rise to 引起
- stem from 源于
- arise from 产生于

四、转折类词汇
- however 然而
- nevertheless 尽管如此
- nonetheless 尽管如此
- on the contrary 相反
- in contrast 相比之下
- whereas 然而
- while 虽然

五、程度类词汇
- completely 完全地
- largely 很大程度上
- partly 部分地
- mainly 主要地
- primarily 首要地
- solely 仅仅
- exclusively 独有地
""",
        "source": "考研英语词汇手册",
        "exam_type": ExamType.KAOYAN,
        "question_type": "词汇",
    },
]


async def add_sample_knowledge():
    """添加示例知识库"""
    print("=" * 50)
    print("添加示例知识库数据")
    print("=" * 50)

    kb_service = KnowledgeBaseService()
    await kb_service.retriever.initialize()

    print(f"\n准备添加 {len(SAMPLE_KNOWLEDGE)} 篇文档...\n")

    results = await kb_service.add_documents_batch(SAMPLE_KNOWLEDGE)

    success_count = sum(1 for r in results if r.get("status") == "success")
    total_chunks = sum(r.get("chunk_count", 0) for r in results)

    print(f"\n添加完成!")
    print(f"  - 成功: {success_count} 篇")
    print(f"  - 总块数: {total_chunks} 块")

    # 测试搜索
    print("\n测试搜索功能...")
    test_queries = [
        "考研阅读怎么提高",
        "虚拟语气怎么用",
        "托福听力技巧",
        "雅思口语话题",
    ]

    for query in test_queries:
        results = await kb_service.search(query, top_k=2)
        print(f"\n查询: {query}")
        for r in results:
            print(f"  - [{r['score']:.3f}] {r['metadata'].get('title', '未知')}")

    # 统计
    stats = kb_service.get_stats()
    print(f"\n知识库统计:")
    print(f"  - 总块数: {stats['total_chunks']}")

    print("\n" + "=" * 50)
    print("知识库初始化完成!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(add_sample_knowledge())
