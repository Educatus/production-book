from pathlib import Path as FilePath
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch, PathPatch
from matplotlib.path import Path
import numpy as np

OUT = FilePath(__file__).resolve().parent / "figures"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

# 1. Gramdi pipe synthesis
fig, ax = plt.subplots(figsize=(11, 4.6))
ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
# pipe segments
ax.add_patch(Rectangle((0.7, 1.9), 3.0, 1.2, facecolor="#d9eaf7", edgecolor="#1f4e79", lw=2))
ax.add_patch(Rectangle((3.7, 2.25), 1.4, 0.5, facecolor="#f6b26b", edgecolor="#7f6000", lw=2))
ax.add_patch(Rectangle((5.1, 1.9), 5.8, 1.2, facecolor="#d9eaf7", edgecolor="#1f4e79", lw=2))
# flow arrow
ax.add_patch(FancyArrowPatch((0.15,2.5),(11.65,2.5),arrowstyle="-|>",mutation_scale=22,lw=2,color="#17365d"))
# leaks
for x in [6.5, 7.35, 8.2]:
    ax.plot([x,x+0.15],[1.9,1.4],color="#9c0006",lw=2)
    ax.scatter([x+0.18],[1.2],s=22,color="#9c0006")
# queue dots
for i in range(6):
    ax.add_patch(Circle((2.2+0.22*i,2.5),0.075,facecolor="#666",edgecolor="none"))
ax.text(2.6,3.45,"Queue and WIP",ha="center",weight="bold")
ax.text(4.4,3.45,"Constraint",ha="center",weight="bold",color="#7f6000")
ax.text(7.4,0.65,"Defect and rework losses",ha="center",weight="bold",color="#9c0006")
ax.text(0.7,4.35,"Customer order",ha="left",weight="bold")
ax.text(10.95,4.35,"Good delivery",ha="right",weight="bold")
ax.text(5.9,4.35,"Pipe length = flow time",ha="center",weight="bold",color="#17365d")
ax.text(5.9,0.1,"Pipe wall/weight = resources and cost; unnecessary thickness = waste",ha="center")
ax.text(4.4,2.5,"B",ha="center",va="center",weight="bold",fontsize=14)
fig.tight_layout()
fig.savefig(OUT / "bnm-gramdi-pipe.png", dpi=220, bbox_inches="tight")
plt.close(fig)

# 2. TOC focusing cycle
fig, ax = plt.subplots(figsize=(8, 6.3)); ax.set_xlim(-1.25,1.25); ax.set_ylim(-1.25,1.25); ax.axis("off")
labels=["1 Identify\nthe constraint","2 Exploit\nthe constraint","3 Subordinate\nother decisions","4 Elevate\nthe constraint","5 Repeat; avoid\ninertia"]
angles=np.deg2rad([90,18,-54,-126,-198])
colors=["#d9eaf7","#fff2cc","#e2f0d9","#fce4d6","#eadcf8"]
for a,l,c in zip(angles,labels,colors):
    x,y=np.cos(a),np.sin(a)
    ax.add_patch(FancyBboxPatch((x-0.31,y-0.17),0.62,0.34,boxstyle="round,pad=0.03,rounding_size=0.04",fc=c,ec="#333",lw=1.5))
    ax.text(x,y,l,ha="center",va="center",fontsize=9.5,weight="bold")
for i,a in enumerate(angles):
    b=angles[(i+1)%len(angles)]
    p1=(0.66*np.cos(a-0.16),0.66*np.sin(a-0.16)); p2=(0.66*np.cos(b+0.16),0.66*np.sin(b+0.16))
    ax.add_patch(FancyArrowPatch(p1,p2,connectionstyle="arc3,rad=-0.18",arrowstyle="-|>",mutation_scale=14,lw=1.5,color="#555"))
ax.text(0,0,"System\nthroughput",ha="center",va="center",fontsize=15,weight="bold",color="#17365d")
fig.tight_layout(); fig.savefig(OUT / "bnm-five-steps.png",dpi=220,bbox_inches="tight"); plt.close(fig)

# 3. Bottleneck state timeline
fig, ax = plt.subplots(figsize=(11,4.8))
resources=["R1","R2","R3","R4"]
states={
"R1":[(0,2.1,"run"),(2.1,0.7,"starve"),(2.8,2.0,"run"),(4.8,0.8,"blocked"),(5.6,2.4,"run")],
"R2":[(0,3.2,"run"),(3.2,0.35,"down"),(3.55,2.7,"run"),(6.25,0.3,"starve"),(6.55,1.45,"run")],
"R3":[(0,1.3,"run"),(1.3,0.8,"starve"),(2.1,1.4,"run"),(3.5,0.9,"blocked"),(4.4,2.0,"run"),(6.4,1.6,"blocked")],
"R4":[(0,1.8,"run"),(1.8,0.6,"starve"),(2.4,0.9,"run"),(3.3,0.5,"starve"),(3.8,1.8,"run"),(5.6,0.7,"down"),(6.3,1.7,"run")],
}
col={"run":"#4f81bd","starve":"#ffd966","blocked":"#f4b183","down":"#c00000"}
for yi,r in enumerate(resources):
    for start,dur,s in states[r]: ax.barh(yi,dur,left=start,height=.55,color=col[s],edgecolor="white")
ax.set_yticks(range(4),resources); ax.invert_yaxis(); ax.set_xlim(0,8); ax.set_xlabel("Observation time (h)"); ax.set_title("Resource-state evidence for a shifting bottleneck")
handles=[plt.Rectangle((0,0),1,1,color=col[s]) for s in ["run","starve","blocked","down"]]
ax.legend(handles,["active","starved","blocked","down"],ncol=4,loc="upper center",bbox_to_anchor=(.5,-.16),frameon=False)
ax.grid(axis="x",color="#ddd",lw=.6)
fig.tight_layout(); fig.savefig(OUT / "bnm-state-timeline.png",dpi=220,bbox_inches="tight"); plt.close(fig)

# 4. Drum-buffer-rope timing
fig, ax = plt.subplots(figsize=(11,4.8)); ax.set_xlim(0,12); ax.set_ylim(0,5); ax.axis("off")
ax.hlines(2.5,0.8,11.3,color="#333",lw=2)
for x,label,ytext in [(1.2,"Release",1.72),(5.8,"Constraint\nstart",1.48),(7.2,"Constraint\nfinish",1.48),(10.7,"Ship",1.72)]:
    ax.vlines(x,2.05,2.95,color="#333",lw=1.5); ax.text(x,ytext,label,ha="center",va="top",weight="bold")
ax.add_patch(FancyArrowPatch((1.2,3.35),(5.8,3.35),arrowstyle="<->",mutation_scale=14,color="#1f4e79",lw=2))
ax.text(3.5,3.62,"Rope: upstream lead time + protective slack",ha="center",color="#1f4e79",weight="bold")
ax.add_patch(FancyArrowPatch((5.8,4.25),(7.2,4.25),arrowstyle="<->",mutation_scale=14,color="#7f6000",lw=2))
ax.text(6.5,4.5,"Drum slot",ha="center",color="#7f6000",weight="bold")
ax.add_patch(FancyArrowPatch((7.2,3.35),(10.7,3.35),arrowstyle="<->",mutation_scale=14,color="#9c0006",lw=2))
ax.text(8.95,3.62,"Shipping buffer",ha="center",color="#9c0006",weight="bold")
ax.text(6.5,.65,"Release is derived backward from the constraint schedule; downstream completion is protected separately.",ha="center")
fig.tight_layout(); fig.savefig(OUT / "bnm-dbr-timeline.png",dpi=220,bbox_inches="tight"); plt.close(fig)

# 5. Method selection matrix
fig, ax=plt.subplots(figsize=(11,5.4)); ax.axis('off')
rows=[
["Load/capacity","Planning data","Static and\ntransparent","Ignores blocking and variability"],
["Utilization/WIP","MES or\nobservation","Fast screen","High use can be a symptom, not a cause"],
["Active-period","State log","Finds shifting\nconstraints","Needs clean event-state definitions"],
["Sensitivity test","Model or trial","Causal throughput\nevidence","More effort; interactions matter"],
["DES/digital twin","Validated\nevent model","Complex routing\nand randomness","Model risk and data burden"],
]
tab=ax.table(cellText=rows,colLabels=["Method","Evidence","Strength","Main caution"],loc='center',cellLoc='left',colLoc='left',colWidths=[.18,.19,.24,.39])
tab.auto_set_font_size(False); tab.set_fontsize(9); tab.scale(1,2.15)
for (r,c),cell in tab.get_celld().items():
    cell.set_edgecolor('#888'); cell.set_linewidth(.6)
    if r==0: cell.set_facecolor('#d9eaf7'); cell.set_text_props(weight='bold')
ax.set_title('Triangulate bottleneck evidence rather than relying on one indicator',pad=16,weight='bold')
fig.tight_layout(); fig.savefig(OUT/'bnm-identification-methods.png',dpi=220,bbox_inches='tight'); plt.close(fig)

print(f"Wrote figures to {OUT}")
