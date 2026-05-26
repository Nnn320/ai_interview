import os
import json
import random

class CareerAgent:
    """职业规划智能体"""

    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.use_mock = not self.api_key

    def plan_career(self, skills, experience, goals):
        """规划职业发展路径"""
        if self.use_mock:
            return self._mock_plan(skills, experience, goals)
        return self._plan_with_llm(skills, experience, goals)

    def _mock_plan(self, skills, experience, goals):
        """模拟职业规划"""
        if not skills and not experience:
            return {
                'current_level': '未知',
                'target_positions': [],
                'learning_path': [],
                'milestones': [],
                'timeline': '建议先明确当前技能和经验',
                'suggestions': ['请提供您的技能和工作经验信息']
            }

        skills_lower = skills.lower() if skills else ''
        exp_lower = experience.lower() if experience else ''
        combined = f"{skills_lower} {exp_lower}"

        # 检测职业类型
        career_type = self._detect_career_type(combined)

        current_level = '初级'
        level_score = 0

        if any(w in exp_lower for w in ['5年', '5+', 'senior', '高级', '资深', '专家', '架构']):
            level_score += 2
        if any(w in exp_lower for w in ['3年', '3+', '中级', 'lead', '主管']):
            level_score += 1
        if any(w in skills_lower for w in ['管理', '协调', '团队', '汇报']):
            level_score += 1

        if level_score >= 2:
            current_level = '高级'
        elif level_score >= 1:
            current_level = '中级'

        # 根据职业类型生成不同的学习路径
        learning_path = self._generate_learning_path(career_type, current_level, skills_lower)
        target_positions = self._generate_target_positions(career_type, current_level, goals)
        milestones = self._generate_milestones(career_type, current_level)
        suggestions = self._generate_suggestions(career_type, current_level, goals)

        return {
            'current_level': current_level,
            'target_positions': target_positions,
            'learning_path': learning_path,
            'milestones': milestones,
            'timeline': '1-3年视个人情况而定',
            'suggestions': suggestions
        }

    def _detect_career_type(self, combined):
        """检测职业类型"""
        if any(k in combined for k in ['python', 'java', '编程', '开发', '代码', '前端', '后端', '全栈', 'iOS', 'Android', '运维', '测试', 'SRE', 'DevOps', 'DBA']):
            return '技术'
        elif any(k in combined for k in ['产品', 'PM', 'PRD', '需求', '原型']):
            return '产品'
        elif any(k in combined for k in ['运营', '增长', '用户', '活动', '社群', '新媒体', '电商']):
            return '运营'
        elif any(k in combined for k in ['前端', 'js', 'javascript', 'css', 'html', 'vue', 'react', 'UI', 'UX', '设计']):
            return '设计/前端'
        elif any(k in combined for k in ['市场', '营销', '推广', '品牌', 'BD', '销售', '商务', '渠道']):
            return '市场/销售'
        elif any(k in combined for k in ['财务', '会计', '审计', '预算', '投融资']):
            return '财务'
        elif any(k in combined for k in ['HR', '招聘', '培训', '薪酬', '人力资源', '人事']):
            return '人力'
        elif any(k in combined for k in ['教师', '讲师', '教学', '培训', '课程']):
            return '教育'
        elif any(k in combined for k in ['医生', '护士', '医疗', '临床']):
            return '医疗'
        elif any(k in combined for k in ['律师', '法务', '合规', '诉讼']):
            return '法律'
        elif any(k in combined for k in ['采购', '供应链', '物流', '仓储', '仓库']):
            return '供应链'
        else:
            return '通用'

    def _generate_learning_path(self, career_type, current_level, skills_lower):
        """根据职业类型生成学习路径"""
        learning_paths = {
            '技术': [
                {'skill': '专业技术深度提升', 'priority': '高', 'time': '3-6个月'},
                {'skill': '项目经验积累', 'priority': '高', 'time': '持续'},
                {'skill': '系统设计能力', 'priority': '中', 'time': '6-12个月'},
                {'skill': '技术视野拓展', 'priority': '中', 'time': '持续'},
            ],
            '产品': [
                {'skill': '产品思维与方法论', 'priority': '高', 'time': '3-6个月'},
                {'skill': '数据分析能力', 'priority': '高', 'time': '3-6个月'},
                {'skill': '行业洞察', 'priority': '中', 'time': '持续'},
                {'skill': '跨部门协作', 'priority': '中', 'time': '持续'},
            ],
            '运营': [
                {'skill': '运营方法论', 'priority': '高', 'time': '3-6个月'},
                {'skill': '数据分析与Excel/SQL', 'priority': '高', 'time': '3-6个月'},
                {'skill': '用户增长策略', 'priority': '中', 'time': '6-12个月'},
                {'skill': '行业资源积累', 'priority': '中', 'time': '持续'},
            ],
            '设计/前端': [
                {'skill': '设计工具精通', 'priority': '高', 'time': '3-6个月'},
                {'skill': '用户体验研究', 'priority': '高', 'time': '3-6个月'},
                {'skill': '前端技术拓展', 'priority': '中', 'time': '6-12个月'},
                {'skill': '设计系统与规范', 'priority': '中', 'time': '持续'},
            ],
            '市场/销售': [
                {'skill': '市场分析与洞察', 'priority': '高', 'time': '3-6个月'},
                {'skill': '商务谈判能力', 'priority': '高', 'time': '3-6个月'},
                {'skill': '客户关系管理', 'priority': '中', 'time': '持续'},
                {'skill': '行业资源积累', 'priority': '中', 'time': '持续'},
            ],
            '财务': [
                {'skill': '财务专业技能', 'priority': '高', 'time': '3-6个月'},
                {'skill': '行业法规了解', 'priority': '高', 'time': '3-6个月'},
                {'skill': '数据分析能力', 'priority': '中', 'time': '6-12个月'},
                {'skill': '业财融合思维', 'priority': '中', 'time': '持续'},
            ],
            '人力': [
                {'skill': 'HR专业技能', 'priority': '高', 'time': '3-6个月'},
                {'skill': '人才识别与招聘', 'priority': '高', 'time': '3-6个月'},
                {'skill': '组织发展', 'priority': '中', 'time': '6-12个月'},
                {'skill': '业务理解能力', 'priority': '中', 'time': '持续'},
            ],
            '教育': [
                {'skill': '专业知识深度', 'priority': '高', 'time': '3-6个月'},
                {'skill': '教学方法优化', 'priority': '高', 'time': '3-6个月'},
                {'skill': '课程设计能力', 'priority': '中', 'time': '6-12个月'},
                {'skill': '学员反馈处理', 'priority': '中', 'time': '持续'},
            ],
            '医疗': [
                {'skill': '专业知识更新', 'priority': '高', 'time': '持续'},
                {'skill': '临床经验积累', 'priority': '高', 'time': '持续'},
                {'skill': '医患沟通', 'priority': '中', 'time': '3-6个月'},
                {'skill': '行业前沿了解', 'priority': '中', 'time': '持续'},
            ],
            '法律': [
                {'skill': '法律法规更新', 'priority': '高', 'time': '持续'},
                {'skill': '案例分析与实务', 'priority': '高', 'time': '持续'},
                {'skill': '客户沟通能力', 'priority': '中', 'time': '3-6个月'},
                {'skill': '行业资源积累', 'priority': '中', 'time': '持续'},
            ],
            '供应链': [
                {'skill': '供应链管理理论', 'priority': '高', 'time': '3-6个月'},
                {'skill': '供应商管理', 'priority': '高', 'time': '3-6个月'},
                {'skill': '成本控制', 'priority': '中', 'time': '6-12个月'},
                {'skill': '数据分析能力', 'priority': '中', 'time': '持续'},
            ],
            '通用': [
                {'skill': '沟通表达', 'priority': '高', 'time': '3-6个月'},
                {'skill': '问题解决能力', 'priority': '高', 'time': '3-6个月'},
                {'skill': '行业知识积累', 'priority': '中', 'time': '持续'},
                {'skill': '人脉资源拓展', 'priority': '中', 'time': '持续'},
            ]
        }

        base_path = learning_paths.get(career_type, learning_paths['通用'])

        if current_level == '初级':
            base_path.append({'skill': '职业素养与习惯', 'priority': '高', 'time': '持续'})
        elif current_level == '高级':
            base_path.append({'skill': '战略思维培养', 'priority': '高', 'time': '6-12个月'})

        return base_path

    def _generate_target_positions(self, career_type, current_level, goals):
        """根据职业类型生成目标职位"""
        targets = {
            '技术': {
                '初级': ['中级工程师', '高级工程师'],
                '中级': ['高级工程师', '技术专家', '技术组长'],
                '高级': ['技术专家', '技术经理', '架构师', '技术总监']
            },
            '产品': {
                '初级': ['产品专员', '产品经理'],
                '中级': ['高级产品经理', '产品总监'],
                '高级': ['产品总监', '高级产品总监', 'VP产品']
            },
            '运营': {
                '初级': ['运营专员', '运营主管'],
                '中级': ['运营经理', '高级运营经理'],
                '高级': ['运营总监', 'COO', 'VP运营']
            },
            '设计/前端': {
                '初级': ['UI设计师', '前端开发'],
                '中级': ['高级设计师', '前端专家'],
                '高级': ['设计专家', '设计总监', '前端架构师']
            },
            '市场/销售': {
                '初级': ['市场专员', '销售代表'],
                '中级': ['市场经理', '销售经理'],
                '高级': ['市场总监', '销售总监', 'CMO']
            },
            '财务': {
                '初级': ['会计', '财务专员'],
                '中级': ['财务经理', '高级财务经理'],
                '高级': ['财务总监', 'CFO']
            },
            '人力': {
                '初级': ['HR专员', 'HR主管'],
                '中级': ['HR经理', '高级HR经理'],
                '高级': ['HR总监', 'CHO']
            },
            '教育': {
                '初级': ['教师/讲师', '教学主管'],
                '中级': ['教学专家', '教学总监'],
                '高级': ['教务总监', '副校长']
            },
            '医疗': {
                '初级': ['住院医师', '主治医师'],
                '中级': ['副主任医师', '主任医师'],
                '高级': ['科室主任', '院领导']
            },
            '法律': {
                '初级': ['律师', '法务专员'],
                '中级': ['高级律师', '法务经理'],
                '高级': ['律所合伙人', '法务总监', 'CCO']
            },
            '供应链': {
                '初级': ['采购专员', '物流专员'],
                '中级': ['采购经理', '物流经理'],
                '高级': ['采购总监', '供应链总监']
            },
            '通用': {
                '初级': ['专员', '主管'],
                '中级': ['经理', '高级经理'],
                '高级': ['总监', 'VP', '总经理']
            }
        }

        base_targets = targets.get(career_type, targets['通用']).get(current_level, [])

        if goals:
            if '管理' in goals.lower():
                base_targets.append('管理路线')
            if '专家' in goals.lower() or '专业' in goals.lower():
                base_targets.append('专家路线')

        return list(set(base_targets))

    def _generate_milestones(self, career_type, current_level):
        """生成里程碑"""
        return [
            {'time': '1-3个月', 'goal': '明确方向，制定详细学习计划'},
            {'time': '3-6个月', 'goal': '核心技能提升，获得实战经验'},
            {'time': '6-12个月', 'goal': '向目标岗位迈进，积累成果'},
            {'time': '1-2年', 'goal': '达成中期目标，建立行业影响力'}
        ]

    def _generate_suggestions(self, career_type, current_level, goals):
        """生成建议"""
        suggestions_map = {
            '技术': {
                '初级': ['选择方向深入，不要泛泛学习', '多参与项目，积累实战经验', '养成技术博客习惯'],
                '中级': ['开始关注技术深度和广度平衡', '培养带人和代码审查能力', '参与技术方案设计'],
                '高级': ['关注技术团队建设', '培养技术战略思维', '参与行业技术社区']
            },
            '产品': {
                '初级': ['学习数据分析方法', '多使用产品，培养产品感', '学会写PRD和原型'],
                '中级': ['关注用户研究方法', '培养跨部门协调能力', '提升商业思维'],
                '高级': ['关注行业趋势和竞争格局', '建立产品方法论', '培养团队管理能力']
            },
            '运营': {
                '初级': ['学会数据分析基础', '多策划和执行活动', '建立运营思维'],
                '中级': ['关注用户增长策略', '培养活动策划能力', '学会数据驱动决策'],
                '高级': ['关注行业最佳实践', '培养团队管理能力', '建立运营体系']
            },
            '通用': {
                '初级': ['提升专业技能', '多承担项目', '建立职业素养'],
                '中级': ['拓宽业务视野', '培养管理能力', '建立行业人脉'],
                '高级': ['制定业务战略', '培养领导力', '建立行业影响力']
            }
        }

        base = suggestions_map.get(career_type, suggestions_map['通用']).get(current_level, [])

        if goals:
            base.append(f'针对您的目标：{goals}，建议重点关注该方向的深入发展')

        return base

    def _plan_with_llm(self, skills, experience, goals):
        """使用LLM规划职业发展"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)

            prompt = f"""你是一个专业的职业规划顾问。请根据以下信息制定职业发展计划。

当前技能：{skills}
工作经验：{experience}
职业目标：{goals}

【重要】这不一定是技术岗位，请根据用户提供的信息判断其职业类型，并给出针对性的规划。

请从以下几个方面进行分析和规划：
1. 当前职业阶段评估（初级/中级/高级）
2. 目标职位建议（不限于技术岗位，可以是任何职能）
3. 技能提升路径（针对其职业类型的具体技能）
4. 时间节点和里程碑
5. 具体可执行的建议

请返回JSON格式的规划：
{{
    "current_level": "当前职级（初级/中级/高级）",
    "career_type": "职业类型（如技术/产品/运营/市场/财务等）",
    "target_positions": ["目标职位1", "目标职位2"],
    "learning_path": [
        {{"skill": "技能名称", "priority": "优先级（高/中/低）", "time": "预计时间"}}
    ],
    "milestones": [
        {{"time": "时间节点", "goal": "目标描述"}}
    ],
    "timeline": "总体时间规划",
    "suggestions": ["建议1", "建议2"]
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
            return self._mock_plan(skills, experience, goals)