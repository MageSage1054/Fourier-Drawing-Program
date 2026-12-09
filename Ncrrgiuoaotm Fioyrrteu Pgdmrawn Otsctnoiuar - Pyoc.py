import json as __v77x
import tkinter as __v158x
from tkinter import filedialog as __v58x, messagebox as __v89x
from pathlib import Path as __v13x
import numpy as __v98x
import pygame as __v120x
__v16x = (1000, 760)
__v4x = 540
__v14x = 256
__v6x = 32
__v8x = 10
__v12x = 10
__v11x = 5
__v9x = 3
__v10x = (150, 150, 150)
__v15x = (26, 37, 49)
__v17x = (78, 205, 190)
__v18x = (255, 166, 105)
__v2x = 'fourier-reconstruction-cache'
__v3x = 1
__v7x = __v120x.Rect(__v16x[0] - 118, 10, 108, 32)
__v5x = __v120x.Rect(__v16x[0] - 234, 10, 108, 32)
__v0x = (235, 240, 244)
__v1x = (35, 45, 55)

def __v51x(__v137x: __v120x.Surface, __v61x: __v120x.font.Font):
    for __v123x, __v78x in ((__v7x, 'Import cache'), (__v5x, 'Export cache')):
        __v120x.draw.rect(__v137x, __v0x, __v123x, border_radius=5)
        __v120x.draw.rect(__v137x, (65, 80, 95), __v123x, 1, border_radius=5)
        __v125x = __v61x.render(__v78x, True, __v1x)
        __v137x.blit(__v125x, __v125x.get_rect(center=__v123x.center))

def __v36x(__v132x: bool):
    __v127x = __v158x.Tk()
    __v127x.withdraw()
    try:
        __v47x = __v58x.asksaveasfilename if __v132x else __v58x.askopenfilename
        return __v47x(parent=__v127x, title='Export Fourier cache' if __v132x else 'Import Fourier cache', defaultextension='.json', filetypes=(('Fourier cache', '*.json'), ('All files', '*.*')))
    finally:
        __v127x.destroy()

def __v133x(__v107x, __v117x: list, __v62x: dict):
    __v108x = {'format': __v2x, 'version': __v3x, 'points': __v117x, 'cache': {'coefficients': {__v95x: float(__v160x) for __v95x, __v160x in __v62x['coefficients'].items()}, 'reconstruction': __v62x['reconstruction'].tolist(), 'x_amplitudes': __v62x['x_amplitudes'].tolist(), 'y_amplitudes': __v62x['y_amplitudes'].tolist()}}
    with __v13x(__v107x).open('w', encoding='utf-8') as __v31x:
        __v77x.dump(__v108x, __v31x, indent=2, allow_nan=False)

def __v81x(__v107x, __v106x: int, __v103x: int):
    with __v13x(__v107x).open('r', encoding='utf-8') as __v31x:
        __v108x = __v77x.load(__v31x)
    if not isinstance(__v108x, dict):
        raise ValueError('The cache file must contain a JSON object.')
    if __v108x.get('format') != __v2x or __v108x.get('version') != __v3x:
        raise ValueError('This file is not a supported Fourier cache.')
    __v117x = __v98x.asarray(__v108x['points'], dtype=float)
    if __v117x.ndim != 2 or __v117x.shape[1] != 2 or len(__v117x) < __v9x or (not __v98x.isfinite(__v117x).all()):
        raise ValueError('The cache must contain at least three valid 2D points.')
    if __v98x.any(__v117x[:, 0] < __v11x) or __v98x.any(__v117x[:, 0] > __v106x - __v11x - 1) or __v98x.any(__v117x[:, 1] < __v11x) or __v98x.any(__v117x[:, 1] > __v103x - __v11x - 1):
        raise ValueError('The cache contains points outside the drawing area.')
    __v29x = __v108x['cache']
    if not isinstance(__v29x, dict) or not isinstance(__v29x.get('coefficients'), dict):
        raise ValueError('The cache is missing its Fourier data.')
    __v42x = {__v95x: float(__v160x) for __v95x, __v160x in __v29x['coefficients'].items()}
    __v57x = {'a0', 'c0'}
    for __v94x in range(1, __v6x + 1):
        __v57x.update((f'a{__v94x}', f'b{__v94x}', f'c{__v94x}', f'd{__v94x}'))
    if set(__v42x) != __v57x:
        raise ValueError('The cache has an unexpected set of Fourier coefficients.')
    __v122x = __v98x.asarray(__v29x['reconstruction'], dtype=float)
    __v162x = __v98x.asarray(__v29x['x_amplitudes'], dtype=float)
    __v166x = __v98x.asarray(__v29x['y_amplitudes'], dtype=float)
    if __v122x.shape != (__v14x * 4, 2):
        raise ValueError('The cache has an invalid reconstruction point array.')
    if __v162x.shape != (__v6x,) or __v166x.shape != (__v6x,):
        raise ValueError('The cache has invalid frequency amplitudes.')
    if not (__v98x.isfinite(list(__v42x.values())).all() and __v98x.isfinite(__v122x).all() and __v98x.isfinite(__v162x).all() and __v98x.isfinite(__v166x).all()):
        raise ValueError('The cache contains non-finite numeric values.')
    return (__v117x.astype(int).tolist(), {'coefficients': __v42x, 'reconstruction': __v122x, 'x_amplitudes': __v162x, 'y_amplitudes': __v166x})

def __v154x(__v88x: str):
    __v127x = __v158x.Tk()
    __v127x.withdraw()
    try:
        __v89x.showerror('Fourier cache error', __v88x, parent=__v127x)
    finally:
        __v127x.destroy()

def __v54x(__v137x: __v120x.Surface, __v117x: list, __v150x: int=None):
    __v140x = __v137x.get_width()
    __v106x = __v140x // 2
    __v120x.draw.rect(__v137x, __v10x, (0, 0, __v106x, __v4x))
    __v120x.draw.line(__v137x, (0, 0, 0), (__v106x, 0), (__v106x, __v4x), 2)
    if len(__v117x) > 1:
        __v120x.draw.lines(__v137x, (0, 120, 255), True, __v117x, 3)
    for __v73x, __v115x in enumerate(__v117x):
        if __v73x == __v150x:
            __v120x.draw.circle(__v137x, (255, 195, 70), __v115x, __v11x + 3)
            __v120x.draw.circle(__v137x, (85, 55, 20), __v115x, __v11x + 3, 2)
        else:
            __v120x.draw.circle(__v137x, (220, 40, 40), __v115x, __v11x)

def __v76x(__v118x: tuple, __v106x: int):
    return 0 <= __v118x[0] < __v106x and 0 <= __v118x[1] < __v4x

def __v37x(__v118x: tuple, __v106x: int):
    __v91x = __v11x
    __v86x = max(__v91x, __v106x - __v11x - 1)
    __v92x = __v11x
    __v87x = max(__v92x, __v4x - __v11x - 1)
    return (min(max(int(round(__v118x[0])), __v91x), __v86x), min(max(int(round(__v118x[1])), __v92x), __v87x))

def __v59x(__v117x: list, __v118x: tuple, __v152x=__v12x):
    if not __v117x:
        return None
    __v49x = [(__v115x[0] - __v118x[0]) ** 2 + (__v115x[1] - __v118x[1]) ** 2 for __v115x in __v117x]
    __v40x = int(__v98x.argmin(__v49x))
    if __v49x[__v40x] <= __v152x ** 2:
        return __v40x
    return None

def __v70x(__v117x: list, __v118x: tuple):
    if len(__v117x) < 2:
        return None
    __v38x = __v98x.asarray(__v118x, dtype=float)
    __v44x = __v98x.asarray(__v117x, dtype=float)
    __v148x = __v44x
    __v142x = __v98x.roll(__v44x, -1, axis=0)
    __v149x = __v142x - __v148x
    __v146x = __v98x.sum(__v149x ** 2, axis=1)
    __v129x = __v98x.where(__v146x > 0, __v146x, 1)
    __v64x = __v98x.sum((__v38x - __v148x) * __v149x, axis=1)
    __v64x = __v98x.clip(__v64x / __v129x, 0, 1)
    __v119x = __v148x + __v64x[:, __v98x.newaxis] * __v149x
    __v49x = __v98x.sum((__v119x - __v38x) ** 2, axis=1)
    __v143x = int(__v98x.argmin(__v49x))
    return (__v143x, (__v143x + 1) % len(__v117x))

def __v72x(__v117x: list, __v118x: tuple, __v106x: int):
    if not __v76x(__v118x, __v106x):
        return (None, False)
    __v96x = __v59x(__v117x, __v118x)
    if __v96x is not None:
        return (__v96x, False)
    __v75x = __v37x(__v118x, __v106x)
    __v41x = __v70x(__v117x, __v75x)
    if __v41x is None:
        __v117x.append(__v75x)
        return (len(__v117x) - 1, True)
    __v60x, __v141x = __v41x
    __v74x = __v141x if __v141x > __v60x else len(__v117x)
    __v117x.insert(__v74x, __v75x)
    return (__v74x, True)

def __v93x(__v117x: list, __v150x: int, __v118x: tuple, __v106x: int):
    if __v150x is None or not 0 <= __v150x < len(__v117x):
        return False
    __v97x = __v37x(__v118x, __v106x)
    if __v117x[__v150x] == __v97x:
        return False
    __v117x[__v150x] = __v97x
    return True

def __v124x(__v117x, __v118x, __v106x):
    if not __v76x(__v118x, __v106x):
        return False
    if len(__v117x) <= __v9x:
        return False
    __v96x = __v59x(__v117x, __v118x)
    if __v96x is not None:
        __v117x.pop(__v96x)
        return True
    return False

def __v69x(__v106x: int, __v103x: int):
    __v34x = __v106x / 2
    __v35x = __v103x / 2
    __v121x = min(__v106x, __v103x) / 3
    __v24x = __v98x.linspace(0, 2 * __v98x.pi, __v8x, endpoint=False)
    return [(round(__v34x + __v121x * __v98x.cos(__v23x)), round(__v35x + __v121x * __v98x.sin(__v23x))) for __v23x in __v24x]

def __v126x(__v117x: list, __v99x: int=__v14x):
    if __v99x <= 0 or __v117x is None:
        return __v98x.empty((0, 2), dtype=float)
    __v44x = __v98x.asarray(__v117x, dtype=float)
    if __v44x.ndim != 2 or __v44x.shape[1] != 2:
        return __v98x.empty((0, 2), dtype=float)
    if len(__v44x) < 2:
        return __v98x.empty((0, 2), dtype=float)
    __v39x = __v98x.vstack((__v44x, __v44x[0]))
    __v145x = __v98x.linalg.norm(__v98x.diff(__v39x, axis=0), axis=1)
    __v159x = __v98x.sum(__v145x)
    if __v159x == 0:
        return __v98x.repeat(__v44x[:1], __v99x, axis=0)
    __v45x = __v98x.concatenate(([0.0], __v98x.cumsum(__v145x)))
    __v48x = __v98x.linspace(0, __v159x, __v99x, endpoint=False)
    __v144x = __v98x.searchsorted(__v45x, __v48x, side='right') - 1
    __v144x = __v98x.minimum(__v144x, len(__v145x) - 1)
    __v148x = __v39x[__v144x]
    __v149x = __v39x[__v144x + 1] - __v148x
    __v147x = __v48x - __v45x[__v144x]
    __v64x = __v147x / __v145x[__v144x]
    return __v148x + __v149x * __v64x[:, __v98x.newaxis]

def __v32x(__v117x: list, __v100x: int):
    __v44x = __v98x.asarray(__v117x, dtype=float)
    if __v44x.size == 0:
        __v44x = __v98x.empty((0, 2), dtype=float)
    if __v44x.ndim != 2 or __v44x.shape[1] != 2:
        raise ValueError('points must be an array of 2D coordinates')
    __v130x = len(__v44x)
    if __v130x == 0:
        __v42x = {'a0': 0.0, 'c0': 0.0}
        for __v94x in range(1, __v100x + 1):
            __v42x.update({f'a{__v94x}': 0.0, f'b{__v94x}': 0.0, f'c{__v94x}': 0.0, f'd{__v94x}': 0.0})
        return __v42x
    __v155x = __v98x.linspace(0, 2 * __v98x.pi, __v130x, endpoint=False)
    __v161x = __v44x[:, 0]
    __v165x = __v44x[:, 1]
    __v42x = {'a0': __v98x.mean(__v161x), 'c0': __v98x.mean(__v165x)}
    for __v94x in range(1, __v100x + 1):
        __v42x[f'a{__v94x}'] = 2 / __v130x * __v98x.sum(__v161x * __v98x.cos(__v94x * __v155x))
        __v42x[f'b{__v94x}'] = 2 / __v130x * __v98x.sum(__v161x * __v98x.sin(__v94x * __v155x))
        __v42x[f'c{__v94x}'] = 2 / __v130x * __v98x.sum(__v165x * __v98x.cos(__v94x * __v155x))
        __v42x[f'd{__v94x}'] = 2 / __v130x * __v98x.sum(__v165x * __v98x.sin(__v94x * __v155x))
    return __v42x

def __v27x(__v117x: list):
    if len(__v117x) < 2:
        return None
    __v131x = __v126x(__v117x)
    if len(__v131x) == 0:
        return None
    __v42x = __v32x(__v131x, __v6x)
    __v155x = __v98x.linspace(0, 2 * __v98x.pi, __v14x * 4, endpoint=False)
    __v164x = __v98x.full_like(__v155x, __v42x['a0'])
    __v167x = __v98x.full_like(__v155x, __v42x['c0'])
    __v162x = []
    __v166x = []
    for __v94x in range(1, __v6x + 1):
        __v164x += __v42x[f'a{__v94x}'] * __v98x.cos(__v94x * __v155x) + __v42x[f'b{__v94x}'] * __v98x.sin(__v94x * __v155x)
        __v167x += __v42x[f'c{__v94x}'] * __v98x.cos(__v94x * __v155x) + __v42x[f'd{__v94x}'] * __v98x.sin(__v94x * __v155x)
        __v162x.append(__v98x.hypot(__v42x[f'a{__v94x}'], __v42x[f'b{__v94x}']))
        __v166x.append(__v98x.hypot(__v42x[f'c{__v94x}'], __v42x[f'd{__v94x}']))
    return {'coefficients': __v42x, 'reconstruction': __v98x.column_stack((__v164x, __v167x)), 'x_amplitudes': __v98x.asarray(__v162x), 'y_amplitudes': __v98x.asarray(__v166x)}

def __v52x(__v137x: __v120x.Surface, __v62x: dict, __v61x: __v120x.font.Font):
    __v140x, __v138x = __v137x.get_size()
    __v106x = __v140x // 2
    __v104x = __v120x.Rect(__v106x, 0, __v140x - __v106x, __v4x)
    __v120x.draw.rect(__v137x, __v10x, __v104x)
    __v120x.draw.line(__v137x, (0, 0, 0), (__v106x, 0), (__v106x, __v4x), 2)
    __v137x.blit(__v61x.render('Fourier reconstruction', True, (45, 55, 65)), (__v106x + 18, 16))
    if __v62x is None:
        return
    __v117x = __v62x['reconstruction']
    __v90x = __v98x.min(__v117x, axis=0)
    __v85x = __v98x.max(__v117x, axis=0)
    __v153x = __v85x - __v90x
    __v83x = 36
    __v26x = max(1, __v104x.width - 2 * __v83x)
    __v25x = max(1, __v4x - 2 * __v83x - 24)
    __v135x = __v26x / __v153x[0] if __v153x[0] > 0 else float('inf')
    __v136x = __v25x / __v153x[1] if __v153x[1] > 0 else float('inf')
    __v134x = min(__v135x, __v136x)
    if not __v98x.isfinite(__v134x):
        __v134x = max(__v135x if __v98x.isfinite(__v135x) else 0, __v136x if __v98x.isfinite(__v136x) else 0)
    __v33x = (__v90x + __v85x) / 2
    __v102x = __v98x.array([__v104x.centerx, (__v4x + 24) / 2])
    __v139x = (__v117x - __v33x) * __v134x + __v102x
    __v139x = __v98x.rint(__v139x).astype(int)
    __v120x.draw.lines(__v137x, (40, 160, 90), True, __v139x.tolist(), 3)

def __v53x(__v137x: __v120x.Surface, __v62x: dict, __v61x: __v120x.font.Font):
    __v140x, __v138x = __v137x.get_size()
    __v105x = __v4x
    __v120x.draw.rect(__v137x, __v15x, (0, __v105x, __v140x, __v138x - __v105x))
    __v137x.blit(__v61x.render('FOURIER FREQUENCY SPECTRUM', True, (225, 235, 240)), (20, __v105x + 12))
    __v111x = 88
    __v112x = __v140x - 28
    __v113x = __v105x + 48
    __v109x = __v105x + 164
    __v114x = __v112x - __v111x
    __v110x = __v109x - __v113x
    if __v62x is None:
        __v88x = __v61x.render('At least three points are required.', True, (165, 180, 190))
        __v137x.blit(__v88x, __v88x.get_rect(center=(__v140x // 2, __v105x + 108)))
        return
    __v162x = __v62x['x_amplitudes']
    __v166x = __v62x['y_amplitudes']
    __v66x = min(len(__v162x), len(__v166x))
    if __v66x == 0:
        return
    __v84x = max(float(__v98x.max(__v162x[:__v66x])), float(__v98x.max(__v166x[:__v66x])))
    __v21x = __v84x * 1.1 if __v84x > 0 else 1.0
    for __v156x in range(5):
        __v63x = __v156x / 4
        __v165x = round(__v109x - __v63x * __v110x)
        __v120x.draw.line(__v137x, (54, 68, 80), (__v111x, __v165x), (__v112x, __v165x), 1)
        __v160x = __v21x * __v63x
        __v157x = __v61x.render(f'{__v160x:.2g}', True, (165, 180, 190))
        __v137x.blit(__v157x, (__v111x - __v157x.get_width() - 9, __v165x - 8))
    __v68x = sorted(set((1, max(1, __v66x // 4), max(1, __v66x // 2), max(1, 3 * __v66x // 4), __v66x)))
    for __v65x in __v68x:
        __v161x = __v111x + round((__v65x - 1) * __v114x / max(1, __v66x - 1))
        __v120x.draw.line(__v137x, (48, 62, 74), (__v161x, __v113x), (__v161x, __v109x), 1)
        __v157x = __v61x.render(str(__v65x), True, (165, 180, 190))
        __v137x.blit(__v157x, __v157x.get_rect(midtop=(__v161x, __v109x + 3)))
    __v120x.draw.line(__v137x, (145, 160, 170), (__v111x, __v113x), (__v111x, __v109x), 1)
    __v120x.draw.line(__v137x, (145, 160, 170), (__v111x, __v109x), (__v112x, __v109x), 1)

    def __v71x(__v22x):
        return [(round(__v111x + __v73x * __v114x / max(1, __v66x - 1)), round(__v109x - __v19x / __v21x * __v110x)) for __v73x, __v19x in enumerate(__v22x[:__v66x])]
    for __v22x, __v43x in ((__v162x, __v17x), (__v166x, __v18x)):
        __v46x = __v71x(__v22x)
        if len(__v46x) > 1:
            __v120x.draw.lines(__v137x, __v43x, False, __v46x, 2)
        elif __v46x:
            __v120x.draw.circle(__v137x, __v43x, __v46x[0], 3)
    __v163x = __v140x - 250
    __v80x = __v105x + 16
    for __v78x, __v43x, __v101x in (('X component', __v17x, -40), ('Y component', __v18x, 100)):
        __v120x.draw.line(__v137x, __v43x, (__v163x + __v101x, __v80x + 8), (__v163x + __v101x + 18, __v80x + 8), 3)
        __v137x.blit(__v61x.render(__v78x, True, (205, 218, 226)), (__v163x + __v101x + 24, __v80x))
    __v20x = __v120x.transform.rotate(__v61x.render('Amplitude', True, (205, 218, 226)), 90)
    __v137x.blit(__v20x, __v20x.get_rect(center=(18, (__v113x + __v109x) // 2)))
    __v67x = __v61x.render('Frequency (n)', True, (205, 218, 226))
    __v137x.blit(__v67x, __v67x.get_rect(center=(__v140x // 2, __v138x - 13)))

def __v82x():
    __v120x.init()
    __v137x = __v120x.display.set_mode(__v16x)
    __v120x.display.set_caption('Fourier Drawing App')
    __v79x = __v120x.font.Font(None, 24)
    __v106x = __v137x.get_width() // 2
    __v117x = __v69x(__v106x, __v4x)
    __v62x = None
    __v30x = True
    __v150x = None
    __v50x = False
    __v128x = True
    while __v128x:
        for __v56x in __v120x.event.get():
            if __v56x.type == __v120x.QUIT:
                __v128x = False
            elif __v56x.type == __v120x.MOUSEBUTTONDOWN:
                if __v56x.button == 1 and __v7x.collidepoint(__v56x.pos):
                    try:
                        __v151x = __v36x(save=False)
                        if __v151x:
                            __v117x, __v62x = __v81x(__v151x, __v106x, __v4x)
                            __v150x = None
                            __v50x = False
                            __v30x = False
                    except (OSError, ValueError, TypeError, KeyError) as __v55x:
                        __v154x(str(__v55x))
                elif __v56x.button == 1 and __v5x.collidepoint(__v56x.pos):
                    try:
                        __v151x = __v36x(save=True)
                        if __v151x:
                            if __v30x:
                                __v62x = __v27x(__v117x)
                                __v30x = False
                            if __v62x is None:
                                raise ValueError('There is no Fourier cache to export.')
                            __v133x(__v151x, __v117x, __v62x)
                    except (OSError, ValueError, TypeError, KeyError) as __v55x:
                        __v154x(str(__v55x))
                elif __v56x.button == 1 and __v76x(__v56x.pos, __v106x):
                    __v150x, __v116x = __v72x(__v117x, __v56x.pos, __v106x)
                    __v50x = __v150x is not None
                    __v30x = __v30x or __v116x
                elif __v56x.button == 3:
                    if __v124x(__v117x, __v56x.pos, __v106x):
                        __v150x = None
                        __v50x = False
                        __v30x = True
            elif __v56x.type == __v120x.MOUSEMOTION:
                __v28x = getattr(__v56x, 'buttons', (False, False, False))
                if __v50x and __v28x[0]:
                    if __v93x(__v117x, __v150x, __v56x.pos, __v106x):
                        __v30x = True
            elif __v56x.type == __v120x.MOUSEBUTTONUP and __v56x.button == 1:
                __v50x = False
        if __v30x:
            __v62x = __v27x(__v117x)
            __v30x = False
        __v137x.fill((255, 255, 255))
        __v54x(__v137x, __v117x, __v150x)
        __v52x(__v137x, __v62x, __v79x)
        __v51x(__v137x, __v79x)
        __v53x(__v137x, __v62x, __v79x)
        __v120x.display.flip()
    __v120x.quit()
if __name__ == '__main__':
    __v82x()
