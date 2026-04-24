"""
知识库初始化脚本
添加示例知识数据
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


# 示例知识数据
SAMPLE_KNOWLEDGE = [
    {
        "title": "考研英语阅读理解解题技巧",
        "content": """
考研英语阅读理解解题技巧

一、先看题目再看文章
在做阅读理解时，建议先快速浏览题目，了解问题类型和关键词，然后带着问题去阅读文章。这样可以提高阅读的针对性，节省时间。

二、定位关键信息
根据题目中的关键词（如人名、地名、时间、专有名词等）在文章中定位相关信息。注意同义替换，出题人往往会用同义词替换原文中的词汇。

三、理解文章结构
考研英语阅读文章通常有以下结构：
- 总分结构：先提出观点，再用例子论证
- 对比结构：对比不同观点或现象
- 问题解决结构：提出问题，分析原因，给出解决方案

四、注意转折词
文章中的转折词（however, but, yet, although等）往往是考点所在，转折后的内容通常是作者的真实观点。

五、主旨题解题技巧
主旨题要关注文章的首段和末段，以及各段的首句。主旨往往出现在这些位置。

六、推断题解题技巧
推断题需要根据文章内容进行合理推断，不能过度推断。答案必须有文章依据，不能凭空想象。

七、词义猜测题
根据上下文线索猜测词义，注意同位语、定语从句、举例等解释性内容。
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "阅读理解",
    },
    {
        "title": "虚拟语气详解",
        "content": """
虚拟语气详解

一、什么是虚拟语气
虚拟语气是一种动词形式，表示说话人的主观愿望、假设、怀疑或建议，而不是客观事实。

二、if条件句中的虚拟语气

1. 与现在事实相反
结构：If + 主语 + 过去式(be动词用were), 主语 + would/could/should/might + 动词原形
例句：If I were you, I would accept the offer.

2. 与过去事实相反
结构：If + 主语 + had + 过去分词, 主语 + would/could/should/might + have + 过去分词
例句：If I had known the truth, I would have told you.

3. 与将来事实相反
结构：If + 主语 + should/were to + 动词原形, 主语 + would/could/should/might + 动词原形
例句：If it should rain tomorrow, we would cancel the trip.

三、混合虚拟语气
当条件从句和主句的时间不一致时，使用混合虚拟语气。
例句：If you had studied harder (过去), you would be a student now (现在).

四、倒装虚拟语气
省略if，将were/had/should提到主语之前。
例句：Were I you, I would accept it. / Had I known, I would have told you.

五、wish后的虚拟语气
- wish + 过去式：表示与现在相反的愿望
- wish + had + 过去分词：表示与过去相反的愿望
例句：I wish I were a bird. / I wish I had studied harder.

六、建议类虚拟语气
在suggest, recommend, demand, require等动词后的that从句中，使用(should) + 动词原形。
例句：I suggest that he (should) go at once.
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "语法",
    },
    {
        "title": "雅思听力技巧",
        "content": """
雅思听力技巧

一、预读题目
在听力开始前，利用时间快速浏览题目，圈出关键词：
- 数字、日期、人名、地名
- 专有名词
- 限定词（most, mainly, only等）

二、注意同义替换
雅思听力中，录音内容往往与题目使用不同的表达方式：
- buy → purchase
- cheap → inexpensive
- difficult → challenging
- help → assist

三、抓住信号词
信号词帮助理解文章结构和答案位置：
- 顺序词：first, second, then, finally
- 转折词：however, but, although
- 因果词：because, so, therefore
- 强调词：important, significant, key point

四、填空题技巧
1. 预测词性：根据空格前后判断需要填名词、动词还是形容词
2. 注意字数限制：通常NO MORE THAN TWO WORDS
3. 检查拼写：拼写错误不得分

五、选择题技巧
1. 先读题干，再看选项
2. 排除法：先排除明显错误的选项
3. 注意干扰项：录音中会提到所有选项，但只有一个是正确答案

六、匹配题技巧
1. 快速浏览所有选项
2. 注意选项中的关键词
3. 听到匹配项后立即标记

七、地图题技巧
1. 先确定起点和方向
2. 注意方位词：north, south, opposite, next to, behind
3. 跟随说话者的移动路线
""",
        "exam_type": ExamType.IELTS,
        "question_type": "听力",
    },
    {
        "title": "托福口语独立话题模板",
        "content": """
托福口语独立话题模板

一、话题类型
1. 个人经历类：描述一次经历、一个人、一个地方
2. 观点类：同意或不同意某个观点
3. 选择类：在两个选项中选择并解释原因

二、答题结构（45秒）

【开头 - 5秒】
直接表明观点或选择
模板：Personally, I believe/choose... because...

【理由1 - 15秒】
First, ... (给出第一个理由和具体例子)
For example, when I... / Take my experience as an example...

【理由2 - 15秒】
Second, ... (给出第二个理由和具体例子)
This is important because... / As a result...

【结尾 - 5秒】
Therefore, I believe/choose... (重申观点)

三、常用句型

表明观点：
- I firmly believe that...
- From my perspective,...
- In my opinion,...

给出理由：
- The primary reason is that...
- Another important factor is...
- What's more,...

举例说明：
- For instance,...
- A good case in point is...
- Let me take... as an example.

四、常见话题准备

1. 学习类
- 最喜欢的科目
- 学习方法
- 老师的影响

2. 生活类
- 最喜欢的休闲活动
- 理想的居住地
- 重要的决定

3. 科技类
- 科技对生活的影响
- 社交媒体的利弊

五、高分技巧
1. 语速适中，发音清晰
2. 使用连接词使答案连贯
3. 具体例子比抽象论述更有说服力
4. 避免长时间停顿
""",
        "exam_type": ExamType.TOEFL,
        "question_type": "口语",
    },
    {
        "title": "考研英语写作模板",
        "content": """
考研英语写作模板

一、小作文（应用文）

1. 建议信模板
Dear [收信人],

I am writing to express my views on [话题]. As a [身份], I would like to offer some suggestions.

First and foremost, it would be beneficial to [建议1]. This is because [原因1].

Additionally, I suggest that [建议2]. By doing so, [预期效果].

I hope you will find these suggestions helpful. I am looking forward to your reply.

Yours sincerely,
Li Ming

2. 投诉信模板
Dear Manager,

I am writing to express my dissatisfaction with [投诉事项].

The problem is that [具体问题]. This has caused [造成的影响].

I would appreciate it if you could [解决方案]. Please contact me at [联系方式] if you need further information.

I look forward to your prompt response.

Yours sincerely,
Li Ming

二、大作文（图画作文）

1. 首段：描述图画
As is vividly depicted in the cartoon, [描述图画内容]. The picture conveys a thought-provoking message that [图画寓意].

2. 中间段：分析原因
Several factors contribute to this phenomenon. To begin with, [原因1]. Moreover, [原因2]. Last but not least, [原因3].

3. 结尾段：给出建议
In view of the analysis above, effective measures should be taken. On the one hand, [建议1]. On the other hand, [建议2]. Only in this way can we [预期效果].

三、常用过渡词

表示递进：furthermore, moreover, in addition, besides
表示转折：however, nevertheless, on the contrary
表示因果：therefore, thus, consequently, as a result
表示总结：in conclusion, to sum up, in short

四、高分句型
1. It is universally acknowledged that...
2. There is no denying that...
3. It goes without saying that...
4. What deserves special attention is...
5. A case in point is...
""",
        "exam_type": ExamType.KAOYAN,
        "question_type": "写作",
    },
]


async def init_knowledge_base():
    """初始化知识库"""
    print("=" * 50)
    print("初始化 EduRAG-Master 知识库")
    print("=" * 50)

    kb_service = KnowledgeBaseService()
    await kb_service.retriever.initialize()

    print(f"\n当前知识库文档数: {kb_service.get_stats()['total_chunks']}")

    print("\n正在添加示例知识...")
    results = await kb_service.add_documents_batch(SAMPLE_KNOWLEDGE)

    success_count = sum(1 for r in results if r.get("status") == "success")
    print(f"\n添加完成: {success_count}/{len(SAMPLE_KNOWLEDGE)} 篇文档")

    print(f"\n更新后知识库文档数: {kb_service.get_stats()['total_chunks']}")

    # 测试搜索
    print("\n测试搜索功能...")
    test_queries = [
        "考研阅读怎么提高",
        "虚拟语气怎么用",
        "雅思听力技巧",
    ]

    for query in test_queries:
        results = await kb_service.search(query, top_k=2)
        print(f"\n查询: {query}")
        for r in results[:2]:
            print(f"  - [{r['id'][:8]}] {r['content'][:50]}... (分数: {r['score']:.3f})")

    print("\n" + "=" * 50)
    print("知识库初始化完成!")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(init_knowledge_base())
