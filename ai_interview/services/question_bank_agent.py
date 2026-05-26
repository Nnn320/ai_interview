import os
import json
import random

class QuestionBankAgent:
    """题库练习智能体 - 完全基于AI大模型生成"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.use_mock = not self.api_key

    def get_job_positions(self):
        """获取所有职位分类"""
        return ['Python开发', 'Java开发', '前端开发', '产品经理', '运营', '通用']

    def get_categories(self):
        """获取所有分类"""
        return ['技术基础', '框架', '高级', '行为面试', '场景题', '项目经验']

    def generate_questions_with_llm(self, job_position=None, category=None, difficulty=None, count=10):
        """使用LLM生成题目"""
        if self.use_mock:
            return []

        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            # 根据职位类型构建不同的提示
            job_type_context = ""
            if job_position:
                if any(k in job_position for k in ['开发', '工程', 'SRE', 'DevOps', '测试']):
                    job_type_context = f"这是一个技术类职位：{job_position}，重点考察技术深度、实践能力和问题解决能力。"
                elif any(k in job_position for k in ['产品', 'PM']):
                    job_type_context = f"这是一个产品类职位：{job_position}，重点考察业务理解、需求分析和跨团队协作能力。"
                elif any(k in job_position for k in ['运营', '增长']):
                    job_type_context = f"这是一个运营类职位：{job_position}，重点考察数据驱动思维、用户洞察和活动策划能力。"
                elif any(k in job_position for k in ['前端', 'FE']):
                    job_type_context = f"这是一个前端职位：{job_position}，重点考察JS/CSS/框架能力和用户体验思维。"
                elif any(k in job_position for k in ['设计', 'UX', 'UI']):
                    job_type_context = f"这是一个设计类职位：{job_position}，重点考察设计思维、工具熟练度和沟通能力。"
                else:
                    job_type_context = f"职位：{job_position}，请根据职位特点生成相应问题。"

            prompt = f"""你是一个专业的面试题库专家。请为以下职位生成{count}道面试练习题。

{job_type_context}

分类要求：{category or '综合'}
难度要求：{difficulty or '中等'}

请生成{count}道多样化的题目，覆盖：
- 专业知识/技能类（针对该职位的核心能力）
- 场景分析/问题解决类（工作中可能遇到的真实场景）
- 项目经验/实践类（考察实际操作能力）
- 软技能/行为类（沟通、协作、学习能力等）

【重要】每道题必须：
1. 问题要具体、针对该职位特点，不要泛泛而问
2. 结合该职位真实工作场景，越具体越好
3. 适合作为面试练习题使用

以JSON数组格式返回，每道题包含：
- "id": 唯一标识符（如"q_1", "q_2"）
- "question": 具体的面试问题（60字以内，简洁明了）
- "category": 问题类型（"专业知识"、"场景分析"、"项目经验"、"软技能"）
- "difficulty": 难度（"简单"、"中等"、"较难"）
- "answer_tips": 答题提示（80-100字，给出回答框架和要点）

只返回JSON数组，不要有任何其他内容。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=3000
            )

            result_text = response.choices[0].message.content
            questions_data = json.loads(result_text)

            # 确保每道题有answer_tips字段
            for q in questions_data:
                if isinstance(q, dict) and 'answer_tips' not in q:
                    q['answer_tips'] = '请结合自身经验作答，注意回答结构清晰、案例具体。'

            return questions_data

        except Exception as e:
            print(f"LLM调用失败: {e}")
            return []

    def get_questions(self, category=None, job_position=None, difficulty=None, limit=20):
        """获取题目列表 - 通过AI生成"""
        if self.use_mock:
            return []

        questions = self.generate_questions_with_llm(
            job_position=job_position,
            category=category,
            difficulty=difficulty,
            count=limit
        )
        return questions

    def get_random_questions(self, count=5, job_position=None):
        """获取随机题目"""
        if self.use_mock:
            return []

        return self.generate_questions_with_llm(
            job_position=job_position,
            count=count
        )

    def get_answer(self, question_id):
        """获取答案提示"""
        return {
            'answer_tips': '请结合自身经验，从多个角度分析和回答这个问题。',
            'category': '通用',
            'difficulty': '中等'
        }

    def get_job_position_stats(self):
        """获取各职位的统计信息"""
        return [{'job': job, 'total': 0, 'categories': []} for job in self.get_job_positions()]