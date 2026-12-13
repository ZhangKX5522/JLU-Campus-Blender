"""Public JLU GIS grid → metres of model. Reference pixels of qianwei.jpg 1700x1168. Use ground contact positions, not rooftops."""
from math import *
def m(x,y):
 u=(x*(4096/1700)-1280)*1.25-957;v=(y*(4096/1700)-384)*1.25-245
 return ((1.02788874*u+.44073064*v)/-1.821677,(.27441031*u-1.65460766*v)/-1.821677)
def tile(x,y,z=3):
 return m((x/(2**(z-2))-512)*1700/4096,(y/(2**(z-2))-9216)*1700/4096)
def rot(x1,y1,x2,y2):
 a,b=m(x1,y1);c,d=m(x2,y2);return degrees(atan2(d-b,c-a))
if __name__=='__main__':
 for xy in [(848,241),(926,515),(1399,762),(1284,685),(1211,635),(1428,784),(763,584),(908,658),(630,480),(650,535)]:print(xy,m(*xy))
 print('east axis from gate into campus',rot(1428,784,1211,635))
