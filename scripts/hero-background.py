# Renders the dot wave behind the top of the site. Then run hero-grade.py on the result.
# blender -b -P scripts/hero-background.py -- 5120 3940 160 /path/to/raw.png
import bpy,sys,math,numpy as np
a=sys.argv[sys.argv.index('--')+1:];W,H,spp,out=int(a[0]),int(a[1]),int(a[2]),a[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=spp;cy.use_denoising=False;cy.transparent_max_bounces=24;cy.max_bounces=2
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
cy.device='GPU'
r=sc.render;r.resolution_x=W;r.resolution_y=H;r.filepath=out;r.film_transparent=False;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co
c.lens=30;co.location=(0,-11,4.6);co.rotation_euler=(math.radians(74),math.radians(-9),0)
c.dof.use_dof=True;c.dof.focus_distance=11;c.dof.aperture_fstop=5.6
def wave(X,Y): return 1.25*np.sin(X*.38+Y*.22+.4)+.65*np.sin(X*.75-Y*.33+1.2)+.35*np.sin(Y*.8+X*.2)+.012*X*X
def emit(attr,strength):
    m=bpy.data.materials.new('e');m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');e=n.nodes.new('ShaderNodeEmission');t=n.nodes.new('ShaderNodeAttribute');t.attribute_name=attr;e.inputs[1].default_value=strength
    n.links.new(t.outputs['Color'],e.inputs[0])
    # brighter in the middle, darker at the rim, so each dot reads as a little sphere
    q=n.nodes.new('ShaderNodeLayerWeight');q.inputs[0].default_value=.5;k=n.nodes.new('ShaderNodeMapRange');k.inputs['To Min'].default_value=1.35*strength;k.inputs['To Max'].default_value=.3*strength;n.links.new(q.outputs['Facing'],k.inputs['Value']);n.links.new(k.outputs[0],e.inputs[1])
    n.links.new(e.outputs[0],o.inputs[0]);return m
def dots(P,rad,col,m):
    me=bpy.data.meshes.new('d');me.from_pydata(P.tolist(),[],[])
    me.attributes.new('rad','FLOAT','POINT').data.foreach_set('value',rad.astype('f'))
    me.attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[col,np.ones(len(col))].astype('f').ravel())
    o=bpy.data.objects.new('d',me);sc.collection.objects.link(o)
    g=bpy.data.node_groups.new('g','GeometryNodeTree');g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=g.nodes;i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');q=N.new('GeometryNodeMeshToPoints');s=N.new('GeometryNodeSetMaterial');s.inputs['Material'].default_value=m;t=N.new('GeometryNodeInputNamedAttribute');t.data_type='FLOAT';t.inputs['Name'].default_value='rad'
    g.links.new(i.outputs[0],q.inputs['Mesh']);g.links.new(t.outputs[0],q.inputs['Radius']);g.links.new(q.outputs[0],s.inputs[0]);g.links.new(s.outputs[0],u.inputs[0])
    o.modifiers.new('g','NODES').node_group=g
def ribbon(guide,width,twist,phase,col,s):
    u=np.linspace(0,1,500);v=np.linspace(-1,1,40);U,V=np.meshgrid(u,v,indexing='ij')
    cx,cy_,cz=guide(U);an=phase+twist*U*math.pi;ww=width*(.35+.65*np.sin(math.pi*U)**.7)
    X=cx+.25*V*ww*np.cos(an);Y=cy_+V*ww*np.cos(an);Z=cz+V*ww*np.sin(an)
    n,k=X.shape;P=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange(n*k).reshape(n,k);f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new('r');me.from_pydata(P.tolist(),[],f.tolist());me.polygons.foreach_set('use_smooth',[True]*len(f))
    me.attributes.new('v','FLOAT','POINT').data.foreach_set('value',V.ravel().astype('f'))
    m=bpy.data.materials.new('s');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes
    o=N.new('ShaderNodeOutputMaterial');ad=N.new('ShaderNodeAddShader');tr=N.new('ShaderNodeBsdfTransparent');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1)
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.6
    at=N.new('ShaderNodeAttribute');at.attribute_name='v';ab=N.new('ShaderNodeMath');ab.operation='ABSOLUTE';ep=N.new('ShaderNodeMath');ep.operation='POWER';ep.inputs[1].default_value=26
    su=N.new('ShaderNodeMath');su.operation='ADD';sc2=N.new('ShaderNodeMath');sc2.operation='MULTIPLY_ADD';sc2.inputs[1].default_value=s;sc2.inputs[2].default_value=.035*s
    L=t.links.new;L(lw.outputs['Facing'],pw.inputs[0]);L(at.outputs['Fac'],ab.inputs[0]);L(ab.outputs[0],ep.inputs[0]);L(pw.outputs[0],su.inputs[0]);L(ep.outputs[0],su.inputs[1]);L(su.outputs[0],sc2.inputs[0]);L(sc2.outputs[0],e.inputs[1]);L(tr.outputs[0],ad.inputs[0]);L(e.outputs[0],ad.inputs[1]);L(ad.outputs[0],o.inputs[0])
    me.materials.append(m);sc.collection.objects.link(bpy.data.objects.new('r',me))
X,Y=np.meshgrid(np.arange(-17,17,.135),np.arange(-9,20,.135),indexing='ij');Z=wave(X,Y)
h=np.clip((Z+1.6)/4.2,0,1);side=np.clip((X+9)/19,0,1)
# green on the left, through cyan, to deep blue on the right
stops=np.array([0,.45,1]);ramp=np.array([[.0,.48,.34],[.0,.36,.58],[.0,.17,.80]]);light=np.array([[.35,1,.70],[.30,.90,1],[.20,.60,1]])
pick=lambda t:np.stack([np.interp(side,stops,t[:,k]) for k in range(3)],-1)
col=pick(ramp)*(.10+.75*h[...,None]**1.6)+pick(light)*(h[...,None]**5)*.36
rad=.0125+.027*h**1.5
# smaller, dimmer dots where the wave is seen edge-on, so the crests don't clog up
gx,gy=np.gradient(Z,.135);n=np.stack([-gx,-gy,np.ones_like(Z)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
view=np.array(co.location)-np.stack([X,Y,Z],-1);view/=np.linalg.norm(view,axis=-1,keepdims=True)
face=np.clip((n*view).sum(-1)/.3,0,1);face=face*face*(3-2*face)
rad=rad*(.5+.5*face);col=col*(.45+.55*face[...,None])
# solid black surface just under the dots, hides the far side of each wave
q=np.arange(Z.size).reshape(Z.shape);f=np.stack([q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]],-1).reshape(-1,4)
me=bpy.data.meshes.new('solid');me.from_pydata(np.stack([X,Y,Z-.05],-1).reshape(-1,3).tolist(),[],f.tolist());me.polygons.foreach_set('use_smooth',[True]*len(f))
m=bpy.data.materials.new('black');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Specular IOR Level'].default_value=0
me.materials.append(m);sc.collection.objects.link(bpy.data.objects.new('solid',me))
dots(np.stack([X,Y,Z],-1).reshape(-1,3),rad.ravel(),col.reshape(-1,3),emit('col',1.0))
g1=lambda U:((U-.5)*30,3+3*np.sin(U*5),2.2+2.0*np.sin(U*6.2+2.6)+2.4*U)
ribbon(g1,1.5,1.3,.3,(.04,.25,.7),.15)
bpy.ops.render.render(write_still=True)
