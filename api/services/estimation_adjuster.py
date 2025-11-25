class EstimationAdjuster:
    def __init__(self):
        self.default_weights = {
            "functionPoint": 0.4,
            "cocomo": 0.25,
            "analogy": 0.20,
            "expert": 0.15
        }
        self.default_productivity = {
            "fpPerPersonMonth": 33.3
        }

    def adjust_parameters(self, feedback_result, current_estimation, original_params=None):
        print("🔧 [Adjuster] Adjusting parameters...")
        
        if not feedback_result.get('adjustmentRatio'):
            raise ValueError("Invalid adjustment ratio")
            
        ratio = max(0.5, min(2.0, feedback_result['adjustmentRatio']))
        
        original_params = original_params or {}
        weights = original_params.get('weights', self.default_weights.copy())
        productivity = original_params.get('productivity', self.default_productivity.copy())
        
        # Adjust weights
        adjusted_weights = self._adjust_weights(weights, ratio)
        
        # Adjust productivity
        adjusted_productivity = self._adjust_productivity(productivity, ratio)
        
        return {
            "weights": adjusted_weights,
            "productivity": adjusted_productivity,
            "adjustmentRatio": ratio,
            "feedback": {
                "module": feedback_result.get('module'),
                "expectedEffort": feedback_result.get('expectedEffort'),
                "currentEffort": feedback_result.get('currentEffort')
            }
        }

    def _adjust_weights(self, weights, ratio):
        new_weights = weights.copy()
        
        if ratio < 1.0:
            # Increase FP weight
            new_weights['functionPoint'] = min(0.5, new_weights['functionPoint'] * (1 + (1 - ratio) * 0.3))
            new_weights['cocomo'] = max(0.15, new_weights['cocomo'] * (1 - (1 - ratio) * 0.2))
        else:
            # Increase Analogy/Expert weight
            new_weights['analogy'] = min(0.30, new_weights['analogy'] * (1 + (ratio - 1) * 0.3))
            new_weights['expert'] = min(0.25, new_weights['expert'] * (1 + (ratio - 1) * 0.3))
            
        # Normalize
        total = sum(new_weights.values())
        for k in new_weights:
            new_weights[k] /= total
            
        return new_weights

    def _adjust_productivity(self, productivity, ratio):
        new_prod = productivity.copy()
        # Inverse relationship: higher effort (ratio > 1) -> lower productivity
        new_prod['fpPerPersonMonth'] = max(15, min(50, new_prod['fpPerPersonMonth'] / ratio))
        return new_prod

    def generate_adjustment_instruction(self, params):
        weights = params['weights']
        productivity = params['productivity']
        feedback = params['feedback']
        ratio = params['adjustmentRatio']
        
        return f"""## 用户反馈调整要求

用户对评估结果提出了反馈：
- **模块名称**：{feedback.get('module')}
- **期望工作量**：{feedback.get('expectedEffort')} 人天
- **当前工作量**：{feedback.get('currentEffort')} 人天
- **调整系数**：{ratio:.2f}

基于用户反馈，已调整算法参数如下：

### 调整后的估算方法权重
- **功能点分析法**：{weights['functionPoint']*100:.1f}%
- **COCOMO模型**：{weights['cocomo']*100:.1f}%
- **类比估算法**：{weights['analogy']*100:.1f}%
- **专家判断法**：{weights['expert']*100:.1f}%

### 调整后的生产率参数
- **功能点生产率**：{productivity['fpPerPersonMonth']:.1f} FP/人月

**重要要求**：
1. 请使用上述调整后的权重和参数重新计算工作量评估
2. 确保"{feedback.get('module')}"的工作量评估结果接近 {feedback.get('expectedEffort')} 人天
3. 其他模块的工作量也应基于调整后的参数重新计算"""

estimation_adjuster = EstimationAdjuster()
