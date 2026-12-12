"""Conceptual floor plan and 3D fallback elevation renderers."""
from io import BytesIO
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def create_floor_plan(plot_width_ft, plot_length_ft, floors=2, plaza=False):
    if min(plot_width_ft, plot_length_ft) <= 0:
        raise ValueError("Plot dimensions must be positive.")
    fig, ax = plt.subplots(figsize=(10, 8), facecolor="#0F172A")
    ax.set_facecolor("#0F172A")
    w, h = float(plot_width_ft), float(plot_length_ft)
    ax.add_patch(Rectangle((0,0), w,h, fill=False, edgecolor="#F59E0B", linewidth=3))
    if plaza:
        rooms = [
            (0,0,w*.48,h*.38,"Shop 1",w*.48,h*.38),
            (w*.52,0,w*.48,h*.38,"Shop 2",w*.48,h*.38),
            (0,h*.42,w*.48,h*.30,"Lobby",w*.48,h*.30),
            (w*.52,h*.42,w*.48,h*.30,"Lift / Stairs",w*.48,h*.30),
            (0,h*.76,w,h*.24,"Apartment / Service Zone",w,h*.24),
        ]
    else:
        rooms = [
            (0,0,w*.42,h*.30,"Car Porch",w*.42,h*.30),
            (w*.46,0,w*.54,h*.30,"Drawing Room",w*.54,h*.30),
            (0,h*.34,w*.55,h*.30,"TV Lounge",w*.55,h*.30),
            (w*.59,h*.34,w*.41,h*.30,"Kitchen",w*.41,h*.30),
            (0,h*.68,w*.48,h*.32,"Master Bed 1",w*.48,h*.32),
            (w*.52,h*.68,w*.48,h*.32,"Bed / Bath",w*.48,h*.32),
        ]
    for x,y,rw,rh,name,_,_ in rooms:
        ax.add_patch(Rectangle((x,y),rw,rh,facecolor="#1E293B",edgecolor="#F59E0B",linewidth=1.5,alpha=.95))
        ax.text(x+rw/2,y+rh/2,f"{name}\n{rw:.1f} × {rh:.1f} ft",ha="center",va="center",
                color="#F8FAFC",fontsize=8)
    ax.set_xlim(-.5,w+.5); ax.set_ylim(-.5,h+.5); ax.set_aspect("equal")
    ax.set_title("Conceptual Ground Floor Plan",color="#F59E0B",fontsize=15,pad=14)
    ax.set_xlabel("Frontage (ft)",color="white"); ax.set_ylabel("Depth (ft)",color="white")
    ax.tick_params(colors="white")
    for s in ax.spines.values(): s.set_color("#64748B")
    fig.tight_layout()
    buf=BytesIO(); fig.savefig(buf,format="png",dpi=180,facecolor=fig.get_facecolor()); plt.close(fig)
    buf.seek(0); return buf

def create_3d_fallback(floors=2, color_theme="White & Charcoal Grey", frontage=30):
    palettes = {
        "White & Charcoal Grey": ("#E5E7EB","#374151","#F59E0B"),
        "Warm Beige & Teak Wood": ("#D6C2A1","#754C24","#B7791F"),
        "Classic Cream & Terracotta": ("#F3E8D0","#B45335","#D97706"),
        "Royal Navy & Off-White": ("#F8FAFC","#172554","#F59E0B")
    }
    wall, accent, trim = palettes.get(color_theme, palettes["White & Charcoal Grey"])
    fig=plt.figure(figsize=(9,6),facecolor="#0F172A")
    ax=fig.add_subplot(111,projection="3d",facecolor="#0F172A")
    height=max(int(floors),1)*3.2
    # Main building mass and facade plane
    verts=[[(0,0,0),(frontage,0,0),(frontage,0,height),(0,0,height)]]
    ax.add_collection3d(Poly3DCollection(verts,facecolors=wall,edgecolors=accent,linewidths=2,alpha=.95))
    # Side wall
    side=[[(frontage,0,0),(frontage,9,0),(frontage,9,height),(frontage,0,height)]]
    ax.add_collection3d(Poly3DCollection(side,facecolors=accent,edgecolors=trim,alpha=.9))
    for floor in range(int(floors)):
        z=floor*3.2+0.8
        for x in [frontage*.18,frontage*.57]:
            ax.bar3d(x, -.12, z, frontage*.17, .16, 1.35, color=accent, shade=True)
        ax.plot([frontage*.08,frontage*.92],[-.18,-.18],[floor*3.2+2.7]*2,color=trim,linewidth=3)
    # Ground-floor entrance and boundary wall
    ax.bar3d(frontage*.39,-.2,.0,frontage*.2,.2,2.4,color=accent,shade=True)
    ax.set_xlim(0,frontage); ax.set_ylim(-1,10); ax.set_zlim(0,height+1)
    ax.view_init(elev=18,azim=-65)
    ax.set_axis_off()
    ax.set_title(f"3D Concept Elevation • {floors} Floors",color="#F59E0B",pad=10)
    fig.tight_layout()
    buf=BytesIO(); fig.savefig(buf,format="png",dpi=180,facecolor=fig.get_facecolor()); plt.close(fig)
    buf.seek(0); return buf
