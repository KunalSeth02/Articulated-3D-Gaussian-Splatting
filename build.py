# Run with blender -b -t 6 --python build.py
import bpy as b, math, json, os
from mathutils import Vector,Matrix
from math import sin,cos,radians
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# A clean GitHub download stores these directories in ZIP files.
for folder in ("mesh", "rgb"):
    os.makedirs(folder, exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=3
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.render.resolution_x=s.render.resolution_y=256
s.render.resolution_percentage=100
s.render.film_transparent=True
s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='Standard'
b.ops.object.armature_add(enter_editmode=True)
rig=b.context.object
a=rig.data.edit_bones[0];a.name='upper';a.head=(-1,0,0);a.tail=(0,0,0)
f=rig.data.edit_bones.new('lower');f.head=a.tail;f.tail=(1,0,0);f.parent=a;f.use_connect=True
b.ops.object.mode_set(mode='OBJECT')
parts=[]
blue=(.025,.28,.76);gold=(1,.28,.035);dark=(.035,.055,.09);white=(.83,.91,1)
def part(x,d,col,bone='upper',z=0):
 if isinstance(d,float): b.ops.mesh.primitive_uv_sphere_add(radius=d,location=(x,0,z))
 else:
  b.ops.mesh.primitive_cube_add(size=1,location=(x,0,z))
  o=b.context.object;o.dimensions=d;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
  m=o.modifiers.new('edge','BEVEL');m.width=min(.034,min(d)*.22);m.segments=3;b.ops.object.modifier_apply(modifier=m.name)
 o=b.context.object
 mat=b.data.materials.new('paint');mat.use_nodes=True
 n=mat.node_tree.nodes;link=mat.node_tree.links.new
 g=n.new('ShaderNodeNewGeometry');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.14,.29,.29)
 link(g.outputs['Normal'],dot.inputs[0])
 k=n.new('ShaderNodeMath');k.operation='ADD';k.inputs[1].default_value=.56;link(dot.outputs['Value'],k.inputs[0])
 e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);link(k.outputs[0],e.inputs[1]);link(e.outputs[0],n.get('Material Output').inputs[0])
 o.data.materials.append(mat)
 b.context.view_layer.update();M=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=bone;o.matrix_world=M;parts.append(o)
for sign,bone,color in [(-1,'upper',blue),(1,'lower',gold)]:
 part(.55*sign,(.87,.18,.16),color,bone)
 part(.98*sign,(.14,.22,.20),dark,bone)
 for i in range(1 if sign<0 else 2):part(sign*(.76+i*.08),(.042,.186,.166),white,bone)
part(0,.196,dark)
for z in (-.18,.18):part(0,(.19,.19,.045),white,z=z)
part(.52,(.33,.065,.024),dark,'lower',.086)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.lens=50;cam.data.sensor_width=36
frames=[];poses=[]
for idx,(bend,twist) in enumerate([(0,0),(30,0),(60,0),(90,0),(120,0),(0,45),(0,90),(0,135),(75,60)]):
 s.frame_set(idx+1)
 p=rig.pose.bones['lower'];R=Matrix.Rotation(radians(bend),4,'Z')@Matrix.Rotation(radians(twist),4,'X')
 p.matrix=R@rig.data.bones['lower'].matrix_local;p.keyframe_insert('rotation_quaternion')
 b.context.view_layer.update()
 assert max(abs(v) for row in (p.matrix@rig.data.bones['lower'].matrix_local.inverted()-R) for v in row)<1e-5
 path='mesh/p%02d.obj'%idx
 with open(path,'w') as h:
  off=1
  for obj in parts:
   h.write('o '+obj.parent_bone+'_'+obj.name+'\n')
   for v in obj.data.vertices:h.write('v %.8f %.8f %.8f\n'%tuple(obj.matrix_world@v.co))
   obj.data.calc_loop_triangles()
   for t in obj.data.loop_triangles:h.write('f '+' '.join(str(off+i) for i in t.vertices)+'\n')
   off+=len(obj.data.vertices)
 poses.append(dict(mesh=path,bend=bend,twist=twist,lower_transform=list(map(list,R))))
 views=[(i*30+shift,el) for el,shift in [(25,0),(-30,15)] for i in range(12)] if not idx else []
 for j,(az,el) in enumerate(views+[(7,78),(106,42),(209,-51),(310,54)]):
  u,v=map(radians,(az,el));cam.location=(3.55*cos(v)*cos(u),3.55*cos(v)*sin(u),3.55*sin(v))
  cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();b.context.view_layer.update()
  W=Matrix.Diagonal((1,-1,-1,1))@cam.matrix_world.inverted()
  name='rgb/p%02d_%02d.png'%(idx,j)
  frames.append(dict(file=name,pose=idx,split='train' if j<len(views) else ('test_pose' if idx else 'test_view'),w2c=list(map(list,W))))
  s.render.filepath=os.path.abspath(name);b.ops.render.render(write_still=True)
s.frame_end=len(poses);s.frame_set(1);s.render.filepath='//preview/'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('arm.blend'))
with open('data.json','w') as h:json.dump(dict(K=[[256*50/36,0,128],[0,256*50/36,128],[0,0,1]],poses=poses,frames=frames),h,indent=2)
