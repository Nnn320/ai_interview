import os
import json
import random

class JDAgent:
    """职位描述解析智能体"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.use_mock = not self.api_key

    def parse_jd(self, jd_text):
        """解析职位描述"""
        if self.use_mock:
            return self._mock_parse(jd_text)
        return self._parse_with_llm(jd_text)

    def _mock_parse(self, jd_text):
        """模拟JD解析"""
        if not jd_text or len(jd_text) < 20:
            return {
                'title': '未知职位',
                'company': '未知公司',
                'key_requirements': [],
                'core_skills': [],
                'responsibilities': [],
                'growth_perspective': '',
                'salary_range': '面议',
                'difficulty_level': '未知',
                'summary': '职位信息不足，无法完整解析'
            }

        text_lower = jd_text.lower()

        # 通用技能关键词 - 不限于技术岗位
        skills_keywords = {
            '通用技能': ['沟通', '表达', '协作', '团队', 'PPT', 'Excel', 'Word', '文档', '报告'],
            '技术': ['Python', 'Java', 'JavaScript', 'Go', '编程', '开发', '代码', 'SQL', '数据库', 'Docker', 'K8s', 'AI', '机器学习'],
            '数据分析': ['数据分析', 'Python', 'R', 'SQL', 'Tableau', 'Excel', 'SPSS', 'BI', '数据可视化'],
            '产品/运营': ['产品', '需求', 'PRD', '原型', 'Axure', 'Figma', '用户', 'AARRR', '留存', '转化', 'GMV'],
            '设计': ['Photoshop', 'Illustrator', 'Figma', 'Sketch', 'UI', 'UX', '设计', '视觉', '创意'],
            '市场/销售': ['市场', '营销', '推广', '品牌', '渠道', '客户', 'BD', '销售', '商务', '谈判'],
            '财务/人力': ['财务', '会计', '预算', '报表', '审计', 'HR', '招聘', '培训', '薪酬', '绩效'],
            '教育': ['教学', '培训', '课程', '讲师', '课件', '学员'],
            '医疗': ['临床', '诊断', '治疗', '患者', '医学'],
            '法律': ['法律', '法规', '合规', '合同', '诉讼', '法务']
        }

        found_skills = []
        for category, words in skills_keywords.items():
            for word in words:
                if word in text_lower:
                    if word not in found_skills:
                        found_skills.append(word)

        found_skills = list(set(found_skills))[:15]

        # 职责关键词
        resp_keywords = []
        if any(w in text_lower for w in ['负责', '主导', '独立']):
            resp_keywords.append('独立工作能力')
        if any(w in text_lower for w in ['团队', '管理', '协调', '指导']):
            resp_keywords.append('团队协作与管理')
        if any(w in text_lower for w in ['优化', '改进', '提升']):
            resp_keywords.append('持续优化意识')
        if any(w in text_lower for w in ['设计', '策划']):
            resp_keywords.append('设计策划能力')
        if any(w in text_lower for w in ['分析', '调研', '研究']):
            resp_keywords.append('分析调研能力')

        # 难度评估
        difficulty = '初级'
        difficulty_score = 0

        if any(w in text_lower for w in ['5年', '5+', '资深', '专家', '高级', '资深', '资深专家']):
            difficulty_score += 2
        if any(w in text_lower for w in ['3年', '3+', '高级', 'leader', '主管']):
            difficulty_score += 1
        if any(w in text_lower for w in ['管理', '总监', '负责人', 'Chief']):
            difficulty_score += 1

        if difficulty_score >= 3:
            difficulty = '高级'
        elif difficulty_score >= 1:
            difficulty = '中级'

        # 硬性要求 vs 加分项
        must_have = []
        nice_to_have = []

        if any(w in text_lower for w in ['本科', '学士', '学历', '大专', '硕士']):
            edu_level = '大专及以上'
            if '本科' in text_lower or '学士' in text_lower:
                edu_level = '本科及以上'
            elif '硕士' in text_lower or '研究生' in text_lower:
                edu_level = '硕士及以上'
            must_have.append(edu_level)

        if any(w in text_lower for w in ['3年', '3年以', '3+', '三年']):
            must_have.append('3年以上相关经验')
        elif any(w in text_lower for w in ['5年', '5年以', '5+', '五年']):
            must_have.append('5年以上相关经验')
        elif any(w in text_lower for w in ['1年', '1年以', '1+', '一年']):
            must_have.append('1年以上相关经验')

        if any(w in text_lower for w in ['沟通', '表达', '协作']):
            nice_to_have.append('良好的沟通表达能力')
        if any(w in text_lower for w in ['学习', '自学', '自驱']):
            nice_to_have.append('强学习能力和自驱力')
        if any(w in text_lower for w in ['责任心', '主动', '积极']):
            nice_to_have.append('责任心强，主动积极')

        # 提取职责
        responsibilities = []
        lines = jd_text.split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 10 and len(line) < 200:
                if any(w in line for w in ['负责', '主导', '参与', '协助', '推动', '制定', '执行']):
                    responsibilities.append(line)
                    if len(responsibilities) >= 5:
                        break

        if not responsibilities:
            responsibilities = [
                '负责核心业务工作',
                '参与部门协作',
                '完成领导交代的任务',
                '持续优化工作流程'
            ][:4]

        # 薪资范围估算
        salary_range = '面议'
        if difficulty == '高级':
            salary_range = '30k-60k'
        elif difficulty == '中级':
            salary_range = '15k-35k'
        else:
            salary_range = '8k-20k'

        # 成长空间
        growth = ''
        if difficulty == '高级':
            growth = '管理层路线（总监/VP）或专家路线（首席专家）'
        elif difficulty == '中级':
            growth = '高级专员/经理 -> 专家/总监'
        else:
            growth = '专员 -> 高级专员/主管 -> 经理'

        summary = f'该职位为{difficulty}岗位，'

        if found_skills:
            summary += f'需要具备{", ".join(found_skills[:5])}等能力。'
        else:
            summary += '需要具备相关工作经验和技能。'

        return {
            'title': self._extract_title(jd_text) or '未识别',
            'company': self._extract_company(jd_text) or '未识别',
            'key_requirements': must_have,
            'core_skills': found_skills,
            'responsibilities': responsibilities[:5],
            'growth_perspective': growth,
            'salary_range': salary_range,
            'difficulty_level': difficulty,
            'nice_to_have': nice_to_have,
            'summary': summary
        }

    def _extract_title(self, text):
        """提取职位名称"""
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) < 30 and len(line) > 0:
                # 常见职位关键词
                keywords = ['工程师', '开发', '经理', '总监', '专家', '架构师', '总监', '主管', '专员',
                           '设计师', '运营', '策划', '助理', '秘书', '顾问', '讲师', '教师', '销售',
                           '市场', 'BD', 'HR', '行政', '财务', '会计', '法务', '合规', '律师',
                           '产品', 'PM', 'COO', 'CFO', 'CTO', 'CEO', 'COO', 'CMO', 'VP']
                for kw in keywords:
                    if kw in line:
                        return line
        return None

    def _extract_company(self, text):
        """提取公司名称"""
        lines = text.split('\n')
        for line in lines[:10]:
            line = line.strip()
            if line and len(line) > 2 and len(line) < 30:
                if not any(w in line.lower() for w in ['职位', '招聘', '岗位', '要求', '职责', '薪资', '福利', '发展', '成长']):
                    return line
        return None

    def _parse_with_llm(self, jd_text):
        """使用LLM解析JD"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            prompt = f"""你是一个专业的HR专家。请解析以下职位描述。

职位描述：
{jd_text}

【重要】这不一定是技术岗位，请根据职位描述判断其职能类型（技术/产品/运营/市场/财务/人力/教育/医疗/法律等），并给出相应的分析。

请提取并返回以下信息：
1. 职位名称
2. 公司名称（如果提到）
3. 硬性要求（必须具备的条件，如学历、经验、专业技能等）
4. 核心技能/能力要求（根据职位类型定制）
5. 主要职责
6. 加分项（优先考虑的条件）
7. 难度级别（初级/中级/高级，根据经验要求和职责判断）
8. 薪资范围（估算，根据难度级别）
9. 成长空间

请返回JSON格式：
{{
    "title": "职位名称",
    "company": "公司名称",
    "key_requirements": ["要求1", "要求2"],
    "core_skills": ["技能1", "技能2"],
    "responsibilities": ["职责1", "职责2"],
    "nice_to_have": ["加分项1", "加分项2"],
    "difficulty_level": "初级/中级/高级",
    "salary_range": "薪资范围",
    "growth_perspective": "成长空间描述",
    "summary": "总体分析"
}}

只返回JSON，不要有其他内容。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000
            )

            result_text = response.choices[0].message.content
            return json.loads(result_text)

        except Exception as e:
            return self._mock_parse(jd_text)