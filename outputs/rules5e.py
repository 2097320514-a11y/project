import json, math, random

ABILITIES=["STR","DEX","CON","INT","WIS","CHA"]
SKILLS={"运动":"STR","特技":"DEX","巧手":"DEX","隐匿":"DEX","奥秘":"INT","历史":"INT","调查":"INT","自然":"INT","宗教":"INT","驯兽":"WIS","洞悉":"WIS","医药":"WIS","察觉":"WIS","求生":"WIS","欺瞒":"CHA","威吓":"CHA","表演":"CHA","游说":"CHA"}
def modifier(score):
    return (int(score)-10)//2
def check(hero, ability, skill, dc, advantage="normal", saving=False):
    if ability not in ABILITIES or not 1<=dc<=30:
        raise ValueError("无效检定")
    if skill and SKILLS.get(skill)!=ability:
        raise ValueError("技能和属性不匹配")
    bonus=modifier(hero["scores"][ability])
    prof=(hero["level"]-1)//4+2
    trained=ability in hero.get("saves",[]) if saving else skill in hero.get("skills",[])
    conditions=hero.get("effects",{})
    exhaustion=conditions.get("exhaustion",{}).get("grade",0)
    if saving and ability in ("STR","DEX") and set(conditions).intersection({"stunned","petrified","unconscious","paralyzed"}):
        return {"dice":[],"bonus":bonus,"total":0,"dc":dc,"success":False}
    bad=exhaustion>=(3 if saving else 1) or (saving and ability=="DEX" and "restrained" in conditions) or (not saving and ("poisoned" in conditions or "frightened" in conditions))
    if bad:advantage="normal" if advantage=="advantage" else "disadvantage"
    rogue=hero["class"]=="游荡者"
    if rogue and hero["level"]>=15 and saving and ability=="WIS":trained=True
    expertise=rogue and not saving and skill in hero["skills"][:4 if hero["level"]>=6 else 2]
    bonus+=prof*(2 if expertise else 1) if trained else 0
    if hero["class"]=="战士" and hero["level"]>=7 and not trained and ability in ("STR","DEX","CON") and not saving:
        bonus+=(prof+1)//2
    dice=[random.randint(1,20) for _ in range(1 if advantage=="normal" else 2)]
    value=max(dice) if advantage=="advantage" else min(dice)
    if rogue and hero["level"]>=11 and trained and not saving:value=max(10,value)
    return {"dice":dice,"bonus":bonus,"total":value+bonus,"dc":dc,"success":value+bonus>=dc}
def initiative(combatants):
    return sorted([dict(name=c["name"],roll=(d:=random.randint(1,20)),total=d+modifier(c["scores"]["DEX"])) for c in combatants],key=lambda c:c["total"],reverse=True)
