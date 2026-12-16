"""Regenerate the README figures from the canonical reconstruction.

Usage: python scripts/make_readme_figures.py . docs/figures
Needs numpy and matplotlib; reads only results/canonical_reconstruction/v1.
"""
import json, sys, csv, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
root=sys.argv[1]; out=sys.argv[2]
d=np.load(f"{root}/results/canonical_reconstruction/v1/points.npz",allow_pickle=False)
xyz,rgb,stage=d["xyz"],d["rgb"]/255,d["stage"]
cams=json.load(open(f"{root}/results/canonical_reconstruction/v1/cameras.json"))["cameras"]
rows=list(csv.DictReader(open(f"{root}/results/canonical_reconstruction/v1/metrics.csv")))
bg="#0f1117"; fg="#d8dbe2"
plt.rcParams.update({"text.color":fg,"axes.labelcolor":fg,"xtick.color":fg,"ytick.color":fg,"axes.edgecolor":"#444","font.size":10})
# fig 1: front view (RGB) + top view with cameras (stage)
lo=np.percentile(xyz,3,axis=0); hi=np.percentile(xyz,97,axis=0); pad=(hi-lo)*0.25
m=np.all((xyz>lo-pad)&(xyz<hi+pad),axis=1)
fig,axs=plt.subplots(1,2,figsize=(11,5.2),facecolor=bg)
ax=axs[0]; ax.set_facecolor(bg)
ax.scatter(xyz[m,0],-xyz[m,1],c=rgb[m],s=14)
ax.set_title("Front view, original point colors",color=fg); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
ax=axs[1]; ax.set_facecolor(bg)
lab=["seed 03–04","+view 05","+view 06","expand 04–05","expand 05–06"]; cols=["#7b5cff","","","#3ddc97","#ffd166"]
for s_ in sorted(set(stage.tolist())):
    k=m&(stage==s_); ax.scatter(xyz[k,0],xyz[k,2],s=10,color=cols[s_],label=f"{lab[s_]} ({(stage==s_).sum()})")
for cam in cams:
    C=np.array(cam["center_world"]); R=np.array(cam["R_world_to_camera"]); z=R.T@np.array([0,0,1])
    ax.annotate("",xy=(C[0]+z[0]*0.8,C[2]+z[2]*0.8),xytext=(C[0],C[2]),arrowprops=dict(arrowstyle="->",color="#ff6b6b",lw=1.4))
    ax.plot(C[0],C[2],"^",color="#ff6b6b",ms=8)
    ax.text(C[0]-0.12,C[2]-0.22,f"view {cam['camera_id']:02d}",color="#ff9b9b",fontsize=8)
ax.set_title("Top view: cameras and map growth by stage",color=fg); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
ax.legend(fontsize=8,facecolor=bg,edgecolor="#444",labelcolor=fg,loc="upper left")
for a in axs:
    for sp in a.spines.values(): sp.set_color("#333")
fig.suptitle(f"Sparse multi-view reconstruction: 386 points, 4 registered cameras  ({(~m).sum()} far outliers not drawn)",color=fg,fontsize=12)
fig.tight_layout(); fig.savefig(f"{out}/reconstruction_3d.png",dpi=140,facecolor=bg)
# fig 2: angle vs reprojection error
ang=np.array([float(r["effective_angle_deg"]) for r in rows]); err=np.array([float(r["max_error_px"]) for r in rows])
acc=np.array([r["accepted"]=="True" for r in rows])
fig,ax=plt.subplots(figsize=(8,4.6),facecolor=bg); ax.set_facecolor(bg)
ax.scatter(ang[acc],err[acc],s=10,color="#5aa9e6",alpha=.7,label=f"accepted ({acc.sum()})")
ax.scatter(ang[~acc],err[~acc],s=34,color="#ff6b6b",edgecolor="white",lw=.5,label=f"rejected: angle or depth check ({(~acc).sum()})")
ax.axvline(2,color="#ffb347",ls="--",lw=1); ax.text(2.1,ax.get_ylim()[1]*0.92,"2° min triangulation angle",color="#ffb347",fontsize=9)
ax.set_xscale("log"); ax.set_xlabel("Effective triangulation angle (degrees, log)"); ax.set_ylabel("Birth-pair reprojection error (SIFT px)")
ax.set_title("Low reprojection error does not mean good geometry",color=fg)
ax.legend(facecolor=bg,edgecolor="#444",labelcolor=fg)
for s in ax.spines.values(): s.set_color("#444")
fig.tight_layout(); fig.savefig(f"{out}/angle_vs_error.png",dpi=140,facecolor=bg)
print(acc.sum(),(~acc).sum(),err[~acc].max())
