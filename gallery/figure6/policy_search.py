"""Finite action search in a fixed, deterministic fee scenario. No observed payoffs."""
import random
import statistics

def search(scenario):
    grid_step=1_000_000
    cap=scenario['solution']['ceiling_pct']/100
    purchases=[round(r['order_bnb']*grid_step) for r in scenario['orders']]
    rate=scenario['guide']['rate_pct']/100
    limit=round(scenario['guide']['floor_bnb']*grid_step)
    def payoff(action):
        fees=[max(round(rate*q),action) for q in purchases]
        return sum(fees) if all(f<=cap*q for f,q in zip(fees,purchases)) else 0
    optimum=max(range(limit+1),key=payoff)
    assert optimum==round(scenario['solution']['floor_bnb']*grid_step)==200
    assert payoff(optimum)==round(scenario['solution']['basket_fees_bnb']*grid_step)
    assert payoff(0)==1800
    # Solve the monotone feasibility problem by bisecting integer fee levels.
    lo,hi=0,limit
    path=[]
    while lo<hi:
        mid=(lo+hi+1)//2
        if payoff(mid)>0:lo=mid
        else:hi=mid-1
        path.append(payoff(lo))
    assert lo==optimum
    # One-state epsilon-greedy bandit. Deterministic returns make the first
    # observation the exact arm mean. Unknown arms start at zero.
    # Initialise at the feasible zero floor. Report the incumbent, not sampled rewards.
    trials=10_000
    checkpoints=[1,3,10,30,100,300,1000,3000,10000]
    sample={t:[] for t in checkpoints}
    for seed in range(101):
        rng=random.Random(141026+seed)
        best=payoff(0)
        for t in range(1,trials+1):
            if rng.random()<.20:
                best=max(best,payoff(rng.randint(0,limit)))
            if t in sample:
                sample[t].append(best)
    rows=[]
    for t,values in sample.items():
        v=sorted(values)
        rows.append(dict(t=t,bisection=path[min(len(path),t)-1],median=statistics.median(v),
                         p10=v[10],p90=v[90],optimal_runs=values.count(payoff(optimum))))
    return dict(unit='millionths of a BNB per basket',fixed_income_at_zero=payoff(0),optimal=payoff(optimum),
                bisection_evaluations=len(path),bisection_path=path,seeds=101,epsilon=.2,trace=rows)
