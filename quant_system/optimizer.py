#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易系统 - 策略优化模块
功能：参数优化、遗传算法、策略评估
"""

import random
import numpy as np
import pandas as pd
from copy import deepcopy
import json


# ============ 策略参数 ============

class StrategyParams:
    """策略参数"""
    
    def __init__(self, **kwargs):
        self.params = kwargs
    
    def to_dict(self):
        return self.params
    
    @staticmethod
    def from_dict(d):
        return StrategyParams(**d)
    
    def mutate(self, mutation_rate=0.1):
        """参数变异"""
        new_params = StrategyParams(**self.params)
        
        for key in new_params.params:
            if random.random() < mutation_rate:
                if isinstance(new_params.params[key], int):
                    new_params.params[key] += random.randint(-5, 5)
                elif isinstance(new_params.params[key], float):
                    new_params.params[key] *= random.uniform(0.8, 1.2)
        
        return new_params
    
    def crossover(self, other):
        """交叉"""
        child1_params = {}
        child2_params = {}
        
        for key in self.params:
            if random.random() < 0.5:
                child1_params[key] = self.params[key]
                child2_params[key] = other.params[key]
            else:
                child1_params[key] = other.params[key]
                child2_params[key] = self.params[key]
        
        return StrategyParams(**child1_params), StrategyParams(**child2_params)


# ============ 策略优化器 ============

class StrategyOptimizer:
    """策略优化器"""
    
    def __init__(self, backtest_func):
        """
        @param backtest_func: 回测函数 (params) -> metrics
        """
        self.backtest_func = backtest_func
        self.best_params = None
        self.best_score = float('-inf')
        self.history = []
    
    def grid_search(self, param_grid, n_jobs=1):
        """
        网格搜索
        @param param_grid: 参数网格 {param: [values]}
        """
        print("开始网格搜索...")
        
        # 生成所有参数组合
        combinations = [{}]
        for param, values in param_grid.items():
            new_combinations = []
            for combo in combinations:
                for value in values:
                    new_combo = combo.copy()
                    new_combo[param] = value
                    new_combinations.append(new_combo)
            combinations = new_combinations
        
        print(f"共 {len(combinations)} 种组合")
        
        results = []
        for i, params in enumerate(combinations):
            print(f"测试 {i+1}/{len(combinations)}: {params}")
            
            try:
                metrics = self.backtest_func(params)
                score = self._calc_score(metrics)
                
                results.append({
                    'params': params,
                    'metrics': metrics,
                    'score': score
                })
                
                if score > self.best_score:
                    self.best_score = score
                    self.best_params = params
                    print(f"  New best! Score: {score:.2f}")
                    
            except Exception as e:
                print(f"  Error: {e}")
        
        # 排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results[:10]  # 返回前10
    
    def genetic_algorithm(self, param_space, population_size=20, generations=10, mutation_rate=0.1):
        """
        遗传算法优化
        @param param_space: 参数空间 {param: (min, max) 或 [values]}
        """
        print(f"开始遗传算法优化 (种群:{population_size}, 迭代:{generations})")
        
        # 初始化种群
        population = []
        for _ in range(population_size):
            params = {}
            for key, space in param_space.items():
                if isinstance(space, list):
                    params[key] = random.choice(space)
                else:
                    params[key] = random.uniform(space[0], space[1])
            population.append(StrategyParams(**params))
        
        for gen in range(generations):
            print(f"\n=== 第 {gen+1}/{generations} 代 ===")
            
            # 评估
            fitness = []
            for params in population:
                try:
                    metrics = self.backtest_func(params.to_dict())
                    score = self._calc_score(metrics)
                    fitness.append(score)
                    
                    if score > self.best_score:
                        self.best_score = score
                        self.best_params = params.to_dict()
                        print(f"New best! Score: {score:.2f}")
                        
                except Exception as e:
                    fitness.append(float('-inf'))
            
            # 记录历史
            self.history.append({
                'generation': gen,
                'best_score': max(fitness),
                'avg_score': np.mean(fitness)
            })
            
            # 选择
            selected = self._selection(population, fitness)
            
            # 交叉
            next_gen = []
            while len(next_gen) < population_size:
                parent1 = random.choice(selected)
                parent2 = random.choice(selected)
                
                child1, child2 = parent1.crossover(parent2)
                
                # 变异
                if random.random() < mutation_rate:
                    child1 = child1.mutate(mutation_rate)
                if random.random() < mutation_rate:
                    child2 = child2.mutate(mutation_rate)
                
                next_gen.extend([child1, child2])
            
            population = next_gen[:population_size]
        
        print(f"\n优化完成! 最佳分数: {self.best_score:.2f}")
        print(f"最佳参数: {self.best_params}")
        
        return self.best_params, self.history
    
    def _calc_score(self, metrics):
        """
        计算综合得分
        目标：最大化收益，最小化风险
        """
        if not metrics:
            return float('-inf')
        
        # 综合评分 = 收益 * 0.4 + 夏普 * 0.3 + 胜率 * 0.2 - 回撤 * 0.1
        score = 0
        
        if 'total_return' in metrics:
            score += metrics['total_return'] * 0.4
        
        if 'sharpe_ratio' in metrics:
            score += metrics['sharpe_ratio'] * 10 * 0.3
        
        if 'win_rate' in metrics:
            score += metrics['win_rate'] * 0.2
        
        if 'max_drawdown' in metrics:
            score -= abs(metrics['max_drawdown']) * 0.1
        
        return score
    
    def _selection(self, population, fitness):
        """轮盘赌选择"""
        # 适应度归一化
        min_fitness = min(fitness)
        if min_fitness < 0:
            fitness = [f - min_fitness + 1 for f in fitness]
        
        total = sum(fitness)
        probabilities = [f / total for f in fitness]
        
        # 选择
        selected = []
        for _ in range(len(population)):
            r = random.random()
            cumulative = 0
            for i, p in enumerate(probabilities):
                cumulative += p
                if cumulative >= r:
                    selected.append(population[i])
                    break
        
        return selected


# ============ 策略评估 ============

class StrategyEvaluator:
    """策略评估器"""
    
    @staticmethod
    def evaluate(metrics):
        """
        评估策略表现
        @return: dict 评估结果
        """
        if not metrics:
            return {'grade': 'F', 'reason': '无数据'}
        
        score = 0
        reasons = []
        
        # 收益率评估
        total_return = metrics.get('total_return', 0)
        if total_return > 50:
            score += 25
            reasons.append('收益率优秀 (>50%)')
        elif total_return > 20:
            score += 20
            reasons.append('收益率良好 (20-50%)')
        elif total_return > 0:
            score += 10
            reasons.append('收益率一般 (0-20%)')
        else:
            reasons.append('收益率为负')
        
        # 夏普比率
        sharpe = metrics.get('sharpe_ratio', 0)
        if sharpe > 2:
            score += 25
            reasons.append('夏普比率优秀 (>2)')
        elif sharpe > 1:
            score += 20
            reasons.append('夏普比率良好 (1-2)')
        elif sharpe > 0:
            score += 10
            reasons.append('夏普比率一般 (0-1)')
        
        # 最大回撤
        dd = abs(metrics.get('max_drawdown', 0))
        if dd < 10:
            score += 25
            reasons.append('回撤控制优秀 (<10%)')
        elif dd < 20:
            score += 20
            reasons.append('回撤控制良好 (10-20%)')
        elif dd < 30:
            score += 10
            reasons.append('回撤控制一般 (20-30%)')
        else:
            reasons.append('回撤过大 (>30%)')
        
        # 胜率
        win_rate = metrics.get('win_rate', 0)
        if win_rate > 60:
            score += 25
            reasons.append('胜率高 (>60%)')
        elif win_rate > 50:
            score += 20
            reasons.append('胜率良好 (50-60%)')
        elif win_rate > 40:
            score += 10
            reasons.append('胜率一般 (40-50%)')
        
        # 评级
        if score >= 90:
            grade = 'A+'
        elif score >= 80:
            grade = 'A'
        elif score >= 70:
            grade = 'B+'
        elif score >= 60:
            grade = 'B'
        elif score >= 50:
            grade = 'C'
        else:
            grade = 'D'
        
        return {
            'grade': grade,
            'score': score,
            'reasons': reasons
        }
    
    @staticmethod
    def compare(strategies_metrics):
        """
        比较多个策略
        @param strategies_metrics: [{name, metrics}]
        """
        results = []
        
        for item in strategies_metrics:
            eval_result = StrategyEvaluator.evaluate(item['metrics'])
            results.append({
                'name': item['name'],
                'grade': eval_result['grade'],
                'score': eval_result['score'],
                'return': item['metrics'].get('total_return', 0),
                'sharpe': item['metrics'].get('sharpe_ratio', 0),
                'drawdown': item['metrics'].get('max_drawdown', 0),
                'win_rate': item['metrics'].get('win_rate', 0)
            })
        
        # 排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results


# ============ 参数推荐 ============

class ParamRecommender:
    """参数推荐"""
    
    # 常用参数模板
    TEMPLATES = {
        'ma_cross': {
            'fast_ma': [3, 5, 7, 10],
            'slow_ma': [10, 15, 20, 30, 60]
        },
        'rsi': {
            'rsi_period': [10, 14, 21],
            'oversold': [20, 25, 30, 35],
            'overbought': [65, 70, 75, 80]
        },
        'breakout': {
            'lookback': [10, 20, 30, 60],
            'threshold': [0.02, 0.03, 0.05]
        },
        'atr': {
            'atr_period': [10, 14, 20],
            'atr_multiplier': [1.5, 2.0, 2.5, 3.0]
        }
    }
    
    @staticmethod
    def get_template(strategy_type):
        """获取参数模板"""
        return ParamRecommender.TEMPLATES.get(strategy_type, {})
    
    @staticmethod
    def suggest_params(strategy_type, market_condition='bull'):
        """
        根据市场情况推荐参数
        @param strategy_type: 策略类型
        @param market_condition: 市场环境 (bull/bear/sideways)
        """
        templates = ParamRecommender.TEMPLATES.get(strategy_type, {})
        
        if not templates:
            return {}
        
        # 市场环境参数调整
        adjustments = {
            'bull': {'fast_ma': 5, 'slow_ma': 20, 'lookback': 20},
            'bear': {'fast_ma': 3, 'slow_ma': 10, 'lookback': 10},
            'sideways': {'fast_ma': 10, 'slow_ma': 30, 'lookback': 30}
        }
        
        adj = adjustments.get(market_condition, adjustments['bull'])
        
        params = {}
        for key, default in adj.items():
            if key in templates:
                params[key] = templates[key][0] if templates[key] else default
        
        return params


# ============ 主函数 ============

def demo_optimization():
    """演示优化流程"""
    print("=" * 60)
    print("策略优化演示")
    print("=" * 60)
    
    # 模拟回测函数
    def mock_backtest(params):
        """模拟回测"""
        # 简单生成随机指标
        return {
            'total_return': random.uniform(-20, 50),
            'sharpe_ratio': random.uniform(-0.5, 3),
            'max_drawdown': random.uniform(5, 30),
            'win_rate': random.uniform(30, 70),
            'total_trades': random.randint(10, 100)
        }
    
    # 网格搜索
    param_grid = {
        'fast_ma': [5, 10, 15],
        'slow_ma': [20, 30, 60],
        'stop_loss': [5, 7, 10]
    }
    
    optimizer = StrategyOptimizer(mock_backtest)
    results = optimizer.grid_search(param_grid)
    
    print("\n网格搜索结果 (Top 5):")
    for i, r in enumerate(results[:5], 1):
        print(f"{i}. Score: {r['score']:.2f} | Return: {r['metrics']['total_return']:.1f}% | Params: {r['params']}")
    
    # 评估最佳策略
    if results:
        best = results[0]
        eval_result = StrategyEvaluator.evaluate(best['metrics'])
        print(f"\n最佳策略评估:")
        print(f"  评级: {eval_result['grade']}")
        print(f"  得分: {eval_result['score']}")
        print(f"  优点: {', '.join(eval_result['reasons'][:2])}")


if __name__ == "__main__":
    demo_optimization()
