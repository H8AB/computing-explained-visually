"""Exact camera coordinates and fixed photo/voice controller traces, without APIs."""
from fractions import Fraction as F


def project(vertices):
    if any(z <= 0 for x, y, z in vertices):
        raise ValueError('This toy only accepts vertices in front of its +z camera')
    return [(F(x, z), F(y, z)) for x, y, z in vertices]


def screen(points):
    return [(F(3, 2)*(u+1), F(3, 2)*(1-v)) for u, v in points]


def barycentric(vertices, point):
    (x0,y0),(x1,y1),(x2,y2)=vertices; x,y=point
    denominator=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
    if not denominator:raise ValueError('Degenerate triangle')
    a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/denominator
    b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/denominator
    return a,b,1-a-b


class Photos:
    def __init__(self):
        self.revision=4; self.live=set('ABC'); self.trash=set(); self.operations={}

    def move(self, expected, ids, op):
        ids=set(ids)
        if expected!=self.revision or not ids or not ids<=self.live or op in self.operations:return False
        self.live-=ids; self.trash|=ids; self.revision+=1
        self.operations[op]=dict(ids=ids,after=self.revision,undone=False)
        return True

    def undo(self, op):
        record=self.operations.get(op)
        if not record or record['undone'] or record['after']!=self.revision:return False
        ids=record['ids']
        if not ids<=self.trash or ids & self.live:return False
        self.trash-=ids; self.live|=ids; self.revision+=1; record['undone']=True
        return True


class Voice:
    def __init__(self):
        self.response='R1';self.item='A1';self.started=1600;self.stopped=None
        self.active=True;self.accepted=[]

    def audio(self, response, item, at):
        if not self.active or response!=self.response or item!=self.item:return False
        if at<self.started:return False
        self.accepted.append(at);return True

    def interrupt(self, at=2260):
        if at<self.started:raise ValueError('Stop precedes playback')
        self.active=False;self.stopped=at
        return dict(cancel_response=self.response,stop_playback=True,
                    truncate_item=self.item,audio_end_ms=at-self.started)


def main():
    near=[(-1,-1,2),(1,-1,2),(0,1,2)];far=[(-2,-2,4),(2,-2,4),(0,2,4)]
    uv=project(near);pixels=screen(uv);weights=barycentric(pixels,(F(3,2),F(3,2)))
    print('149 equal projected outlines:',uv==project(far))
    print('149 normalized vertices:',[[float(x),float(y)] for x,y in uv])
    print('149 screen vertices:',[[float(x),float(y)] for x,y in pixels])
    print('149 center barycentric:',[float(w) for w in weights],'strictly inside:',all(w>0 for w in weights))
    print('149 constant camera-z winner:',min([('far',4),('near',2)],key=lambda item:item[1])[0])
    photos=Photos();photos.revision=5
    print('150 stale revision4:',photos.move(4,'ABC','op9'),'live:',''.join(sorted(photos.live)),'revision:',photos.revision)
    print('150 confirmed revision5:',photos.move(5,'ABC','op9'),'trash:',''.join(sorted(photos.trash)),'revision:',photos.revision)
    print('150 undo op9:',photos.undo('op9'),'live:',''.join(sorted(photos.live)),'revision:',photos.revision)
    voice=Voice();voice.audio('R1','A1',1600);control=voice.interrupt()
    print('151 first audio after speech end ms:',1600-1000,'= VAD300 + transport100 + model150 + setup50')
    print('151 interruption reaction ms:',2260-2200,'= detect50 + playback-stop10')
    print('151 controls:',control)
    print('151 late R1 audio at2300 accepted:',voice.audio('R1','A1',2300))
    print('Scope: fixed geometry, versioned photo state and synthetic timestamps; no GPU renderer, user study, audio capture or model/service measurement')


if __name__=='__main__':main()
