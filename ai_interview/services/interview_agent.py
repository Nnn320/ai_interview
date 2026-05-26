import os
import json
import random

class InterviewAgent:
    """AI 模拟面试官智能体"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.use_mock = not self.api_key

    def generate_questions(self, job_title, requirements='', responsibilities=''):
        """根据职位生成面试问题"""
        if self.use_mock:
            return self._mock_generate_questions(job_title, requirements, responsibilities)
        return self._generate_with_llm(job_title, requirements, responsibilities)

    def _mock_generate_questions(self, job_title, requirements, responsibilities):
        """模拟生成面试问题"""
        combined = f"{job_title} {requirements} {responsibilities}".lower()

        base_questions = {
            '技术': [
                '请介绍一下你自己，以及你最近参与的最有挑战性的项目是什么？',
                '你在项目中遇到的最大技术难题是什么？你是如何解决的？',
                '请描述你熟悉的某项技术的原理，以及在实际项目中是如何应用的？',
                '如果让你设计一个系统，你会考虑哪些关键因素？请举例说明',
                '你如何保持对新技术的学习和跟进？能分享最近学习的成果吗？'
            ],
            '产品': [
                '请描述一个你曾经主导的产品从概念到上线的完整过程？',
                '你如何处理用户需求与技术实现之间的矛盾？',
                '当产品方向与团队意见不一致时，你通常如何协调？',
                '请分享一个失败的产品案例，你从中学到了什么？',
                '你如何判断一个产品功能的价值和优先级？'
            ],
            '运营': [
                '请描述一个你运营过的最成功的活动，效果如何？',
                '你如何通过数据驱动运营决策？能分享一个具体案例吗？',
                '当用户增长遇到瓶颈时，你会如何分析和解决？',
                '你如何建立用户运营策略，提升用户留存和活跃度？',
                '请分享一次处理危机公关的经历，你是如何应对的？'
            ],
            '管理': [
                '你如何制定团队目标和绩效评估标准？',
                '请描述一次你需要激励团队的困难经历',
                '如何处理团队成员之间的冲突？',
                '你如何培养下属的成长和职业发展？',
                '当团队士气低落时，你会采取什么措施？'
            ]
        }

        q_type = '技术'
        for key in base_questions:
            if key in combined:
                q_type = key
                break
        if any(k in combined for k in ['开发', '工程', 'software', 'engineer', 'python', 'java', '前端', '后端']):
            q_type = '技术'
        elif any(k in combined for k in ['产品', 'manager', 'PM']):
            q_type = '产品'

        questions = base_questions[q_type]
        selected = random.sample(questions, min(4, len(questions)))
        selected.append(f'为什么你对这个{job_title}职位感兴趣？你期望在这个岗位上实现什么目标？')

        if responsibilities:
            selected.append(f'你如何理解这个职位的日常工作？请结合{job_title}的职责谈谈你的理解。')

        return selected

    def _mock_generate_custom_questions(self, job_title, requirements, responsibilities, count=5):
        """模拟生成自定义职位题目（无API时使用）"""
        combined = f"{job_title} {requirements} {responsibilities}".lower()

        job_type = '技术'
        if any(k in combined for k in ['产品', 'PM', '经理']):
            job_type = '产品'
        elif any(k in combined for k in ['运营', '增长', '用户', '新媒体', '电商']):
            job_type = '运营'
        elif any(k in combined for k in ['前端', 'js', 'javascript', 'css', 'html', 'vue', 'react']):
            job_type = '前端'

        base_questions = {
            '技术': [
                '请介绍一下你在该领域最擅长的技术栈是什么？',
                '你在项目中遇到的最大技术挑战是什么？如何解决的？',
                '请描述一个你主导或深度参与的项目，你在其中的角色是什么？',
                '如果让你设计一个相关的系统架构，你会考虑哪些因素？',
                '你如何保持对新技术的学习和跟进？',
            ],
            '产品': [
                '请描述一个你从0到1完成的产品，你是如何做需求分析的？',
                '你如何判断一个需求的价值和优先级？',
                '如果用户反馈某个功能体验很差，你会如何处理？',
                '请分享一个你失败的产品案例，你从中学到了什么？',
                '你如何与研发团队有效协作，确保产品按计划推进？',
            ],
            '运营': [
                '请描述一个你运营过的最成功的活动，效果如何？',
                '你如何通过数据驱动运营决策？能分享一个案例吗？',
                '如果用户增长遇到瓶颈，你会如何分析和突破？',
                '你如何建立用户分层运营策略？',
                '你如何理解这个岗位的工作内容？',
            ],
            '前端': [
                '请介绍一下你对前端技术栈的理解和实践经验。',
                '你在项目中遇到过哪些浏览器兼容性问题？如何解决的？',
                '请描述一个你印象深刻的前端性能优化案例。',
                '你如何理解前端工程化？在项目中如何实践？',
                '如果让你设计一个可复用的组件，你会考虑哪些方面？',
            ]
        }

        questions = base_questions.get(job_type, base_questions['技术'])
        selected = random.sample(questions, min(count, len(questions)))

        result = []
        for i, q in enumerate(selected):
            result.append({
                'id': f'mock_{i+1}',
                'question': q,
                'category': '专业知识' if i % 2 == 0 else '场景分析',
                'difficulty': '中等',
                'answer_tips': f'请结合{job_title}相关的经验作答，注意回答结构清晰、案例具体。'
            })

        return result

    def _generate_with_llm(self, job_title, requirements, responsibilities):
        """使用 LLM 生成个性化面试问题"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            job_type_analysis = ""
            combined = f"{job_title} {requirements} {responsibilities}".lower()

            if any(k in combined for k in ['产品', 'PM', 'product', '经理', '总监']):
                job_type_analysis = "这是一个产品类岗位，应重点考察：业务理解、需求分析、产品设计、数据驱动思维、跨团队协作、用户洞察能力。"
            elif any(k in combined for k in ['运营', '增长', '用户运营', '活动', '电商运营', '新媒体']):
                job_type_analysis = "这是一个运营类岗位，应重点考察：数据驱动思维、用户增长策略、活动策划和执行、数据分析能力、用户运营方法论。"
            elif any(k in combined for k in ['前端', 'FE', 'html', 'css', 'javascript', 'js', 'vue', 'react']):
                job_type_analysis = "这是一个前端类岗位，应重点考察：JS/CSS/框架原理、性能优化、工程化思维、组件设计、用户体验意识。"
            elif any(k in combined for k in ['后端', '后端开发', 'server', 'backend', 'Java', 'Python', 'Go', 'Node']):
                job_type_analysis = "这是一个后端开发岗位，应重点考察：语言底层原理、数据库、缓存、API设计、微服务架构、性能优化。"
            elif any(k in combined for k in ['测试', 'QA', 'test', '自动化']):
                job_type_analysis = "这是一个测试类岗位，应重点考察：测试策略、自动化测试、测试工具、性能测试、质量保障体系。"
            elif any(k in combined for k in ['算法', 'AI', '机器学习', 'ML', '深度学习']):
                job_type_analysis = "这是一个算法/AI类岗位，应重点考察：算法原理、模型理解、实践经验、问题建模能力。"
            elif any(k in combined for k in ['设计', 'UX', 'UI', '视觉']):
                job_type_analysis = "这是一个设计类岗位，应重点考察：设计思维、工具熟练度、用户研究、沟通表达、设计方法论。"
            elif any(k in combined for k in ['市场', '营销', 'BD', '销售']):
                job_type_analysis = "这是一个市场/销售类岗位，应重点考察：市场洞察、商务谈判、资源整合、客户关系、行业理解。"
            else:
                job_type_analysis = f"请根据职位'{job_title}'的特点，生成针对性的面试问题。"

            prompt = f"""你是一个专业的面试官。请基于以下职位信息，生成5-6个针对性的面试问题。

职位名称：{job_title}
职位要求：{requirements or '未提供'}
岗位职责：{responsibilities or '未提供'}

【职位类型分析】
{job_type_analysis}

【重要】请根据职位类型生成不同类型的问题：
- 如果是技术类职位：考察技术深度、原理理解、实践能力、问题排查
- 如果是非技术类职位：考察业务理解、工作方法、案例分析、软技能

每道问题必须：
1. 具体、针对该职位，不要泛泛而问
2. 与职位要求和工作场景高度相关
3. 能够区分候选人能力水平

以JSON数组格式返回，每个问题只包含question字段。
只返回JSON数组，不要有其他内容。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500
            )

            result_text = response.choices[0].message.content
            questions_data = json.loads(result_text)

            return [q['question'] if isinstance(q, dict) else q for q in questions_data]

        except Exception as e:
            return self._mock_generate_questions(job_title, requirements, responsibilities)

    def generate_job_custom_questions(self, job_title, requirements, responsibilities, count=5):
        """根据用户自定义职位生成题库（AI生成）"""
        if self.use_mock:
            return self._mock_generate_custom_questions(job_title, requirements, responsibilities, count)

        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            job_type_analysis = ""
            combined = f"{job_title} {requirements} {responsibilities}".lower()

            if any(k in combined for k in ['产品', 'PM', 'product', '经理', '总监']):
                job_type_analysis = "这是一个产品类岗位，应重点考察：业务理解、需求分析、产品设计、数据驱动思维、跨团队协作、用户洞察能力。"
            elif any(k in combined for k in ['运营', '增长', '用户运营', '活动', '电商运营', '新媒体']):
                job_type_analysis = "这是一个运营类岗位，应重点考察：数据驱动思维、用户增长策略、活动策划和执行、数据分析能力、用户运营方法论。"
            elif any(k in combined for k in ['前端', 'FE', 'html', 'css', 'javascript', 'js', 'vue', 'react']):
                job_type_analysis = "这是一个前端类岗位，应重点考察：JS/CSS/框架原理、性能优化、工程化思维、组件设计、用户体验意识。"
            elif any(k in combined for k in ['后端', '后端开发', 'server', 'backend', 'Java', 'Python', 'Go', 'Node']):
                job_type_analysis = "这是一个后端开发岗位，应重点考察：语言底层原理、数据库、缓存、API设计、微服务架构、性能优化。"
            elif any(k in combined for k in ['测试', 'QA', 'test', '自动化']):
                job_type_analysis = "这是一个测试类岗位，应重点考察：测试策略、自动化测试、测试工具、性能测试、质量保障体系。"
            elif any(k in combined for k in ['算法', 'AI', '机器学习', 'ML', '深度学习']):
                job_type_analysis = "这是一个算法/AI类岗位，应重点考察：算法原理、模型理解、实践经验、问题建模能力。"
            elif any(k in combined for k in ['设计', 'UX', 'UI', '视觉']):
                job_type_analysis = "这是一个设计类岗位，应重点考察：设计思维、工具熟练度、用户研究、沟通表达、设计方法论。"
            elif any(k in combined for k in ['市场', '营销', 'BD', '销售']):
                job_type_analysis = "这是一个市场/销售类岗位，应重点考察：市场洞察、商务谈判、资源整合、客户关系、行业理解。"
            elif any(k in combined for k in ['数据', '分析', 'BI', '数据分析师']):
                job_type_analysis = "这是一个数据分析类岗位，应重点考察：数据分析方法论、SQL/Python技能、数据可视化、业务洞察能力。"
            elif any(k in combined for k in ['运维', 'SRE', 'DevOps', '基础设施']):
                job_type_analysis = "这是一个运维/DevOps类岗位，应重点考察：Linux系统、网络、容器、K8s、监控、自动化运维能力。"
            elif any(k in combined for k in ['安全', '安全工程师', '渗透测试']):
                job_type_analysis = "这是一个安全类岗位，应重点考察：安全漏洞、Web安全、密码学、安全架构、安全运维。"
            elif any(k in combined for k in ['架构', '架构师', '技术负责人']):
                job_type_analysis = "这是一个架构类岗位，应重点考察：系统设计、技术选型、架构优化、团队技术提升、跨团队协调。"
            else:
                job_type_analysis = f"请根据职位'{job_title}'的特点，生成针对性的面试问题。"

            prompt = f"""你是一个专业的面试题库专家。请仔细分析以下职位信息，生成{count}道针对性的面试练习题。

职位名称：{job_title}
职位要求：{requirements or '未提供'}
岗位职责：{responsibilities or '未提供'}

【职位类型分析】
{job_type_analysis}

【重要】请根据职位类型生成不同类型的问题：

如果这是技术类职位（如开发、工程师、SRE等）：
- 技术原理和底层机制
- 框架和工具的使用
- 代码实现和性能优化
- 系统设计和架构
- 实际问题排查

如果这是非技术类职位（如产品、运营、设计、市场等）：
- 业务理解和行业洞察
- 工作方法和流程
- 案例分析和项目经验
- 沟通协作和问题解决
- 职业规划和学习能力

请生成{count}道题，覆盖不同类型：
- 专业知识/技能类
- 场景分析/案例类
- 项目经验/实践类
- 软技能/行为类

每道题必须：
1. 问题要具体、针对该职位，不要泛泛而问
2. 结合该职位真实工作场景
3. 能够实际区分候选人能力

以JSON数组格式返回，每道题包含：
- "id": 唯一标识符（如"q_1", "q_2"）
- "question": 具体的面试问题
- "category": 问题类型（"专业知识"、"场景分析"、"项目经验"、"软技能"）
- "difficulty": 难度（"简单"、"中等"、"较难"）
- "answer_tips": 答题提示（80-100字，指导如何结构化回答）

只返回JSON数组，不要有其他内容。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2500
            )

            result_text = response.choices[0].message.content
            questions_data = json.loads(result_text)

            for q in questions_data:
                if isinstance(q, dict) and 'answer_tips' not in q:
                    q['answer_tips'] = '请结合自身经验作答，注意回答结构清晰、案例具体。'

            return questions_data

        except Exception as e:
            print(f"LLM调用失败，降级到mock模式: {e}")
            return self._mock_generate_custom_questions(job_title, requirements, responsibilities, count)

    def evaluate_answer(self, question, answer):
        """评估用户回答"""
        if self.use_mock:
            return self._mock_evaluate(question, answer)
        return self._evaluate_with_llm(question, answer)

    def _mock_evaluate(self, question, answer):
        """模拟评估回答"""
        score = random.uniform(6.0, 9.5)

        if len(answer) < 20:
            score = random.uniform(4.0, 6.0)
        elif len(answer) < 50:
            score = random.uniform(5.5, 7.5)
        elif len(answer) > 100:
            score = random.uniform(7.5, 9.5)

        suggestions = []
        if score < 7:
            suggestions.append('建议回答更具体一些，结合实际案例')
        if len(answer.split()) < 30:
            suggestions.append('可以适当展开，回答更详细一些')
        if '我觉得' in answer or '可能' in answer:
            suggestions.append('可以更自信一些，用更肯定的语气')
        else:
            suggestions.append('回答很有见地，继续保持')

        return {
            'score': round(score, 1),
            'suggestions': suggestions,
            'strength': '回答结构清晰，内容充实' if score > 7 else '回答基本到位，可以更具体一些',
            'improvement': '建议增加具体案例支撑' if score < 8 else '回答质量很高，继续保持'
        }

    def _evaluate_with_llm(self, question, answer):
        """使用 LLM 评估回答"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            prompt = f"""你是一个专业的面试评估专家。请评估以下面试回答。

问题：{question}
回答：{answer}

请从以下几个方面评估：
1. 回答的完整性和深度
2. 逻辑性和结构化程度
3. 是否结合了实际经验
4. 表达能力和沟通技巧

请返回JSON格式：
{{
    "score": 分数(0-10),
    "suggestions": ["建议1", "建议2"],
    "strength": "优势",
    "improvement": "改进点"
}}

只返回JSON，不要有其他内容。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )

            result_text = response.choices[0].message.content
            return json.loads(result_text)

        except Exception as e:
            return self._mock_evaluate(question, answer)

    def generate_final_report(self, interview_id, history):
        """生成最终面试报告"""
        if self.use_mock:
            return self._mock_generate_report(history)
        return self._generate_report_with_llm(history)

    def _mock_generate_report(self, history):
        """模拟生成报告"""
        if not history:
            return {
                'total_score': 0,
                'feedback': '无面试记录',
                'strengths': [],
                'areas_for_improvement': [],
                'overall_comment': ''
            }

        scores = [h['score'] for h in history if h.get('score')]
        avg_score = sum(scores) / len(scores) if scores else 0

        strengths = ['表达清晰', '逻辑性强', '有实战经验', '态度认真']
        improvements = ['可以更具体', '增加案例支撑', '注意时间控制']

        if avg_score >= 8:
            level = '优秀'
            comment = '整体表现优秀，具备较强的专业能力和经验。建议继续保持并发扬优势。'
        elif avg_score >= 7:
            level = '良好'
            comment = '表现良好，有一定专业能力。可以针对薄弱环节继续提升。'
        elif avg_score >= 6:
            level = '一般'
            comment = '表现一般，需要加强某些方面的能力。建议多积累经验，多做总结。'
        else:
            level = '需提升'
            comment = '目前能力与岗位要求有一定差距，建议系统学习相关知识，多做项目练习。'

        return {
            'total_score': round(avg_score, 1),
            'level': level,
            'feedback': comment,
            'strengths': strengths[:2],
            'areas_for_improvement': improvements[:2],
            'overall_comment': comment,
            'question_count': len(history),
            'score_distribution': {
                'excellent': len([s for s in scores if s >= 9]),
                'good': len([s for s in scores if 7 <= s < 9]),
                'fair': len([s for s in scores if 6 <= s < 7]),
                'poor': len([s for s in scores if s < 6])
            }
        }

    def _generate_report_with_llm(self, history):
        """使用 LLM 生成报告"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            answers_summary = '\n'.join([
                f"Q{i+1}: {h['question']}\nA: {h['answer']}\nScore: {h.get('score', 'N/A')}\n"
                for i, h in enumerate(history)
            ])

            prompt = f"""你是一个专业的面试评估专家。请根据以下面试记录生成综合评估报告。

面试记录：
{answers_summary}

请返回详细的JSON评估报告：
{{
    "total_score": 总分(0-10),
    "level": 评级(优秀/良好/一般/需提升),
    "feedback": 综合评价,
    "strengths": ["优势1", "优势2"],
    "areas_for_improvement": ["改进点1", "改进点2"],
    "overall_comment": 总体评语,
    "recommendation": 录用建议
}}

只返回JSON。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000
            )

            result_text = response.choices[0].message.content
            return json.loads(result_text)

        except Exception as e:
            return self._mock_generate_report(history)