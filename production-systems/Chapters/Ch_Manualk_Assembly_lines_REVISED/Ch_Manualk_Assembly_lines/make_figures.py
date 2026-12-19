from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import networkx as nx

OUT=Path('/home/oai/share/Ch_Manualk_Assembly_lines/figures')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'black','axes.labelcolor':'black','text.color':'black','xtick.color':'black','ytick.color':'black'})

tasks={'A':38,'B':42,'C':26,'D':55,'E':32,'F':48,'G':61,'H':24,'I':45,'J':36,'K':28,'L':40}
edges=[('A','B'),('A','C'),('B','D'),('B','E'),('C','F'),('D','G'),('E','G'),('E','H'),('F','I'),('H','I'),('G','J'),('G','K'),('I','K'),('J','L'),('K','L')]
pos={'A':(0,1),'B':(1,1.5),'C':(1,.5),'D':(2,1.9),'E':(2,1.1),'F':(2,.3),'G':(3,1.65),'H':(3,.8),'I':(3,.25),'J':(4,1.7),'K':(4,.55),'L':(5,1.15)}
G=nx.DiGraph(edges)
fig,ax=plt.subplots(figsize=(10,4.2))
nx.draw_networkx_edges(G,pos,ax=ax,arrows=True,arrowstyle='-|>',arrowsize=17,width=1.2,edge_color='0.25',min_source_margin=20,min_target_margin=20)
nx.draw_networkx_nodes(G,pos,ax=ax,node_color='white',edgecolors='black',node_size=1600,linewidths=1.2)
labels={k:f'{k}\n{v} s' for k,v in tasks.items()}
nx.draw_networkx_labels(G,pos,labels=labels,ax=ax,font_size=9)
ax.set_xlim(-.5,5.5); ax.set_ylim(-.05,2.25); ax.axis('off')
ax.set_title('Precedence diagram for the running example',loc='left',fontweight='bold')
fig.tight_layout(); fig.savefig(OUT/'manual-line-precedence.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# Yamazumi with value-added, necessary NVA, NVA categories; task segments sum to station load.
stations={
'S1':[('A',30,6,2),('B',34,6,2),('E',25,5,2)],
'S2':[('D',45,7,3),('C',21,4,1),('H',17,5,2)],
'S3':[('G',50,8,3),('J',29,5,2)],
'S4':[('F',39,6,3),('I',36,6,3)],
'S5':[('K',22,4,2),('L',32,6,2)]}
# totals mirror task times by category; station loads:112,105,97,93,68
fig,ax=plt.subplots(figsize=(9,5))
colors=['white','0.65','0.25']; hatches=['','///','xxx']; labels_cat=['Value-added','Necessary non-value-added','Non-value-added']
for xi,(s,items) in enumerate(stations.items()):
    bottom=0
    for task,va,nnva,nva in items:
        for val,fc,ha in zip([va,nnva,nva],colors,hatches):
            if val:
                ax.bar([xi],[val],bottom=[bottom],width=.64,color=fc,edgecolor='black',hatch=ha,linewidth=.8)
                bottom+=val
        ax.text(xi,bottom-1.5,task,ha='center',va='top',fontsize=8,bbox=dict(facecolor='white',edgecolor='none',alpha=.65,pad=.5))
    ax.text(xi,bottom+2,f'{bottom} s',ha='center',fontsize=9)
ax.axhline(120,color='black',linewidth=1.5,linestyle='--')
ax.text(4.55,121.5,'Design cycle time = 120 s',ha='right',va='bottom',fontsize=9)
ax.set_xticks(range(len(stations)),stations.keys()); ax.set_ylabel('Work content per unit (s)'); ax.set_ylim(0,134)
ax.spines[['top','right']].set_visible(False); ax.grid(axis='y',color='0.9',linewidth=.6)
legend=[patches.Patch(facecolor=c,edgecolor='black',hatch=h,label=l) for c,h,l in zip(colors,hatches,labels_cat)]
ax.legend(handles=legend,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.12),frameon=False)
ax.set_title('Yamazumi chart: work content by station and category',loc='left',fontweight='bold')
fig.tight_layout(); fig.savefig(OUT/'manual-line-yamazumi.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# Method selection schematic
fig,ax=plt.subplots(figsize=(10,4.8)); ax.axis('off'); ax.set_xlim(0,10); ax.set_ylim(0,6)
def box(x,y,w,h,text,fc='white',lw=1.2):
    p=patches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.04,rounding_size=.08',facecolor=fc,edgecolor='black',linewidth=lw)
    ax.add_patch(p); ax.text(x+w/2,y+h/2,text,ha='center',va='center',wrap=True,fontsize=9); return p
def arr(x1,y1,x2,y2): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',color='black',lw=1.1))
box(3.7,5,2.6,.65,'Define model and validation data',fc='0.9')
box(.3,3.45,2.7,1.0,'Simple, deterministic,\nsmall / urgent decision')
box(3.65,3.45,2.7,1.0,'Moderate model, exactness\nvaluable, solver tractable')
box(7,3.45,2.7,1.0,'Large or rich variant,\ntime limit dominates')
box(.3,1.7,2.7,1.05,'Precedence-feasible LPT\n+ manual review')
box(3.65,1.7,2.7,1.05,'MILP (warm-start with\nheuristic; report gap)')
box(7,1.7,2.7,1.05,'Metaheuristic / matheuristic\n+ bounds and replication')
box(2.0,.25,6, .75,'Validate all candidates by constraints, ergonomics, and—when times vary—Monte Carlo simulation',fc='0.9')
for x in [1.65,5,8.35]: arr(5,5,x,4.48)
for x in [1.65,5,8.35]: arr(x,3.43,x,2.78); arr(x,1.68,5,.98)
ax.set_title('Solution-method selection is based on model burden, not task count alone',loc='left',fontweight='bold')
fig.tight_layout(); fig.savefig(OUT/'manual-line-method-selection.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# Simulation flow diagram
fig,ax=plt.subplots(figsize=(10,4.2)); ax.axis('off'); ax.set_xlim(0,12); ax.set_ylim(0,5)
def b2(x,y,w,h,t,fc='white'):
 p=patches.FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.05',facecolor=fc,edgecolor='black',linewidth=1.1); ax.add_patch(p); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8.5,wrap=True)
def a2(x1,y1,x2,y2): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',lw=1.1,color='black'))
items=[(0.2,3.0,1.8,1.0,'Fit task-time\ndistributions'),(2.3,3.0,1.8,1.0,'Choose station\nassignment'),(4.4,3.0,1.8,1.0,'Choose finite\nbuffer vector'),(6.5,3.0,1.8,1.0,'Run one verified\nDES trajectory'),(8.6,3.0,1.8,1.0,'Replicate with\nindependent seeds'),(10.5,3.0,1.3,1.0,'Estimate mean\nand CI')]
for q in items:b2(*q)
for i in range(len(items)-1): a2(items[i][0]+items[i][2],3.5,items[i+1][0],3.5)
b2(3.3,.8,2.4,1.0,'Mean criterion not\nconfirmed',fc='0.9'); b2(6.3,.8,2.4,1.0,'Mean criterion\nconfirmed',fc='0.9'); b2(9.4,.8,2.1,1.0,'Report stations,\nbuffers, WIP, CI')
a2(11.15,3.0,7.5,1.82); ax.text(9.5,2.18,'yes',fontsize=8)
a2(8.72,1.3,9.38,1.3)
a2(6.3,1.3,5.72,1.3); ax.text(5.95,1.5,'no',fontsize=8)
a2(4.5,.8,4.5,.35); a2(4.5,.35,3.2,.35); a2(3.2,.35,3.2,3.0)
ax.set_title('Monte Carlo replication of DES for station and finite-buffer design',loc='left',fontweight='bold')
fig.tight_layout(); fig.savefig(OUT/'manual-line-monte-carlo.png',dpi=220,bbox_inches='tight'); plt.close(fig)
print('figures created')
