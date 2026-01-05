from splipy import surface_factory, curve_factory, volume_factory, Volume
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from splipy.io import G2, STL

def plot_2D_curve(curve, show_controlpoints=False):
    t = np.linspace(curve.start(), curve.end(), 150)
    x = curve(t)
    plt.plot(x[:,0], x[:,1])
    if(show_controlpoints):
        plt.plot(curve[:,0], curve[:,1], 'rs-')
    plt.axis('equal')
    plt.show()
    
def plot_2D_surface(surface):
    u = np.linspace(surface.start('u'), surface.end('u'), 30)
    v = np.linspace(surface.start('v'), surface.end('v'), 30)
    x = surface(u,v)
    plt.plot(x[:,:,0],   x[:,:,1],   'k-')
    plt.plot(x[:,:,0].T, x[:,:,1].T, 'k-')
    plt.axis('equal')
    plt.show()

def plot_3D_curve(curve):
    t = np.linspace(curve.start(), curve.end(), 150)
    x = curve(t)
    fig = plt.gcf()
    ax = fig.add_subplot(111, projection='3d')
    ax.plot(x[:,0], x[:,1], x[:,2])
    plt.axis('equal')
    plt.show()
    
def plot_3D_surface(surface):
    u = np.linspace(surface.start('u'), surface.end('u'), 30)
    v = np.linspace(surface.start('v'), surface.end('v'), 30)
    x = surface(u,v)
    fig = plt.gcf()
    ax = fig.add_subplot(111, projection='3d')
    ax.plot_surface(  x[:,:,0], x[:,:,1], x[:,:,2])
    ax.plot_wireframe(x[:,:,0], x[:,:,1], x[:,:,2], edgecolor='k', linewidth=1)
    plt.axis('equal')
    plt.show()

def plot_3D_volumes(volume):
    fig = plt.gcf()
    ax = fig.add_subplot(111, projection='3d')
    for face in volume.faces():
        u = np.linspace(face.start('u'), face.end('u'), 30)
        v = np.linspace(face.start('v'), face.end('v'), 30)
        x = face(u,v)
        ax.plot_surface(  x[:,:,0], x[:,:,1], x[:,:,2])
        ax.plot_wireframe(x[:,:,0], x[:,:,1], x[:,:,2], edgecolor='k', linewidth=1)
    plt.axis('equal')
    plt.show()

def chamfer_rectangle(srf, c):
     srf = srf.clone()
     u0,u1 = srf.bases[0].domain()
     v0,v1 = srf.bases[1].domain()
     W = np.linalg.norm(srf(u1,v0) - srf(u0,v0))
     H = np.linalg.norm(srf(u0,v1) - srf(u0,v0))
     srf.reparam((0,W), direction='u')
     srf.reparam((0,H), direction='v')
     srf.insert_knot(   c/2, direction='u')
     srf.insert_knot( W-c/2, direction='u')
     srf.insert_knot(   c/2, direction='v')
     srf.insert_knot( H-c/2, direction='v')
     # lower left corner
     dx = (srf[1,0] + srf[0,1]) / 2.0 - srf[0,0]
     srf[0,0] += dx
     srf[1,1] += dx

     # lower right corner
     dx = (srf[-2,0] + srf[-1,1]) / 2.0 - srf[-1,0]
     srf[-1, 0] += dx
     srf[-2, 1] += dx

     # upper left corner
     dx = (srf[1,-1] + srf[0,-2]) / 2.0 - srf[0,-1]
     srf[ 0,-1] += dx
     srf[ 1,-2] += dx

     # upper right corner
     dx = (srf[-2,-1] + srf[-1,-2]) / 2.0 - srf[-1,-1]
     srf[-1,-1] += dx
     srf[-2,-2] += dx
     return srf

def finger_scaling(L, W, H, y):
     """Compute scaling factor for three fingers cross section along length L.
     These are all normal distributed fingers.

     :param L: Length along finger
     :param W: Maximum width of finger
     :param H: Maximum height of finger
     :param y: evaluation point along y-axis
     :return: Scaling factor at length L
     """
     centers = [L/6, 2*L/5, 3*L/4]

     return 1 - H * (np.exp(-(y-centers[0])**2 / (2*(W/6)**2)) +
                     np.exp(-(y-centers[1])**2 / (2*(W/6)**2)) +
                     np.exp(-(y-centers[2])**2 / (2*(W/6)**2)) )




W = 15
H = 7
L = 60
x = [[0,0], [L/3,0], [2*L/3,0], [L,0], 
     [7*L/6,0], [8*L/6,0], [9*L/6,L/5]]

crv = curve_factory.bezier(x)
crv.set_dimension(3)
crv.refine(20)
# square = curve_factory.polygon([[0,0], [W,0], [W,H], [0,H]], closed=True)

# t = np.linspace(crv.start(0), crv.end(0), 100)
# x = crv(t)
# srf = surface_factory.sweep(crv, square)
# plot_3D_surface(srf)

srf = surface_factory.square() * (W,H)
srf = srf.rotate(np.pi/2, normal=(0,1,0))
# srf -= srf.center()
srf -= srf[-1]
srf = chamfer_rectangle(srf, c=1.5)

# cp = np.ndarray((srf.shape[0], srf.shape[1], crv.shape[0], 3))
# for i,t in enumerate(crv.bases[0].greville()):
#      print(f't={t}, i={i} x={crv(t)}')
#      cp[:,:,i,:] = srf.controlpoints + crv(t)

surfs = []
for i,t in enumerate(crv.bases[0].greville()):
     dx = crv.derivative(t)
     theta = np.arctan2(dx[1], dx[0])
     scale = 1 - 0.73 * (i / (crv.shape[0]-1))**3
     s = srf.clone()
     s.rotate(theta)
     s *= scale
     s = (s - s.center()) * finger_scaling(7*L/6, 25, .25, crv(t)[0]) + s.center()
     print(finger_scaling(7*L/6, 25, .25, crv(t)[0]))
     s += crv(t)
     surfs.append(s)
vol = volume_factory.loft(surfs)


# vol = Volume(srf.bases[0], srf.bases[1], crv.bases[0], cp)
# for i, c in enumerate(vol.controlpoints):
      #print(f'Controlpoints #{i:3d}: {c}')
# c = vol.controlpoints
# print(c.shape)
# print(c)
# plot_3D_volumes(vol)

with G2('icepick.g2') as myfile:
     myfile.write(vol)
     # for i,t in enumerate(crv.bases[0].greville()):
          # myfile.write(srf + crv(t))
     myfile.write(srf*1.5 - [0,10,0])

with STL('icepick.stl') as myfile:
     myfile.write(vol)