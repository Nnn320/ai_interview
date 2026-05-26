import os
import json
import random
import base64

class ResumeAgent:
    """简历分析智能体"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.use_mock = not self.api_key

    def analyze_resume(self, resume_content, job_target='', file_name=''):
        """分析简历内容 - 支持文本或文件"""
        # 判断是文件还是纯文本
        if file_name and (file_name.endswith('.pdf') or file_name.endswith('.docx') or file_name.endswith('.txt')):
            # 文件模式 - 需要解析文件
            return self._analyze_file(resume_content, file_name, job_target)
        else:
            # 纯文本模式
            if self.use_mock:
                return self._mock_analyze(resume_content, job_target)
            return self._analyze_with_llm(resume_content, job_target)

    def _analyze_file(self, file_content, file_name, job_target):
        """解析文件并分析"""
        try:
            if file_name.endswith('.pdf'):
                text = self._extract_pdf_text(file_content)
            elif file_name.endswith('.docx'):
                text = self._extract_docx_text(file_content)
            elif file_name.endswith('.txt'):
                text = file_content.decode('utf-8') if isinstance(file_content, bytes) else file_content
            else:
                text = file_content.decode('utf-8') if isinstance(file_content, bytes) else file_content

            if not text:
                return {
                    'score': 0,
                    'highlights': [],
                    'suggestions': ['无法解析文件内容'],
                    'keywords': [],
                    'missing': ['文件格式不支持'],
                    'summary': '无法解析该文件格式，请使用TXT或PDF格式'
                }

            if self.use_mock:
                return self._mock_analyze(text, job_target)
            return self._analyze_with_llm(text, job_target)

        except Exception as e:
            return {
                'score': 0,
                'highlights': [],
                'suggestions': [f'文件解析失败: {str(e)}'],
                'keywords': [],
                'missing': ['文件解析错误'],
                'summary': f'文件解析失败，请确保文件格式正确'
            }

    def _extract_pdf_text(self, file_content):
        """提取PDF文本"""
        try:
            from PyPDF2 import PdfReader
            from io import BytesIO
            reader = PdfReader(BytesIO(file_content))
            text = ''
            for page in reader.pages:
                text += page.extract_text() or ''
            return text
        except:
            # 如果没有PyPDF2，返回提示
            return None

    def _extract_docx_text(self, file_content):
        """提取DOCX文本"""
        try:
            from docx import Document
            from io import BytesIO
            doc = Document(BytesIO(file_content))
            text = ''
            for para in doc.paragraphs:
                text += para.text + '\n'
            return text
        except:
            return None

    def _mock_analyze(self, resume_text, job_target):
        """模拟简历分析"""
        if not resume_text or len(resume_text) < 20:
            return {
                'score': 0,
                'highlights': [],
                'suggestions': ['简历内容过少，请添加更多信息'],
                'keywords': [],
                'missing': ['建议添加工作经历', '建议添加技能特长'],
                'summary': '简历内容不足，无法进行完整分析'
            }

        # 通用关键词识别 - 不限于技术岗位
        keywords_map = {
            '技术': ['Python', 'Java', '编程', '开发', '代码', '系统', '数据库', 'SQL', 'Docker', 'K8s', 'Git', 'AI', '机器学习'],
            '管理': ['团队', '管理', '协调', '项目', '绩效', 'leader', '带领', '负责', '汇报'],
            '产品': ['产品', '需求', '用户', '功能', '迭代', '竞品', 'PRD', '原型'],
            '运营': ['运营', '增长', '用户', '数据', '活动', 'KPI', 'DAU', '留存', '转化'],
            '市场': ['市场', '营销', '推广', '品牌', '渠道', '客户', 'BD', '销售', '商务'],
            '设计': ['设计', 'UI', 'UX', '视觉', '创意', '交互', '原型', 'Photoshop', 'Figma'],
            '财务': ['财务', '会计', '审计', '预算', '成本', '报表', '税务', '投融资'],
            '人力': ['HR', '招聘', '培训', '绩效', '薪酬', '员工关系', '人才'],
            '行政': ['行政', '采购', '后勤', '资产', '流程', '制度'],
            '教育': ['教学', '培训', '课程', '讲师', '学员', '教育']
        }

        found_keywords = []
        text_lower = resume_text.lower()

        for category, words in keywords_map.items():
            for word in words:
                if word.lower() in text_lower:
                    found_keywords.append(word)

        found_keywords = list(set(found_keywords))[:10]

        score = random.uniform(6.5, 8.5)
        score += 1 if len(resume_text) > 500 else 0
        score += 0.5 if len(found_keywords) > 5 else 0

        suggestions = []
        if len(resume_text) < 200:
            suggestions.append('简历内容较少，建议补充更多详细信息')
        if len(found_keywords) < 3:
            suggestions.append('建议突出专业技能，增加关键词曝光')
        if '项目' not in text_lower and '经历' not in text_lower:
            suggestions.append('建议添加项目经验或工作经历的详细描述')
        if '技能' not in text_lower and '擅长' not in text_lower:
            suggestions.append('建议添加技能特长 section')
        if score > 7.5:
            suggestions.append('简历整体质量不错，可以继续完善细节')
        else:
            suggestions.append('建议使用结构化格式，让信息更清晰')
            suggestions.append('可以添加量化的成果数据，增强说服力')

        highlights = []
        if len(found_keywords) > 3:
            highlights.append('技能关键词丰富，与目标岗位匹配度较高')
        if len(resume_text) > 300:
            highlights.append('内容充实，信息量足够')
        if any(w in text_lower for w in ['负责', '主导', '独立']):
            highlights.append('展现了责任感和独立工作能力')

        missing = []
        if '教育' not in text_lower:
            missing.append('教育背景')
        if '时间' not in text_lower and '年限' not in text_lower:
            missing.append('工作年限信息')
        if not any(c in text_lower for c in ['@', '电话', '微信']):
            missing.append('联系方式')

        return {
            'score': round(min(score, 10), 1),
            'highlights': highlights,
            'suggestions': suggestions[:4],
            'keywords': found_keywords,
            'missing': missing,
            'summary': f'简历分析完成，得分{round(score, 1)}分。检测到{len(found_keywords)}个关键词，整体结构需要优化。'
        }

    def _analyze_with_llm(self, resume_text, job_target):
        """使用LLM分析简历"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            prompt = f"""你是一个专业的简历评估专家。请分析以下简历内容。

简历内容：
{resume_text}

目标岗位：{job_target or '未指定'}

请从以下几个方面分析：
1. 内容完整性和结构（个人信息、教育背景、工作经历、技能特长等）
2. 关键词匹配度（与目标岗位的匹配程度）
3. 表达的专业性（语言表达是否专业、规范）
4. 成果量化程度（是否有具体数据和成果）

请返回JSON格式：
{{
    "score": 总分(0-10),
    "highlights": ["亮点1", "亮点2"],
    "suggestions": ["建议1", "建议2"],
    "keywords": ["关键词1", "关键词2"],
    "missing": ["缺失内容1", "缺失内容2"],
    "summary": "总体评价"
}}

只返回JSON，不要有其他内容。"""

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800
            )

            result_text = response.choices[0].message.content
            return json.loads(result_text)

        except Exception as e:
            return self._mock_analyze(resume_text, job_target)