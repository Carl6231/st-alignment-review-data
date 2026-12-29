# Figure 3 organic method genealogy tree layout parameters (130 approaches, 7 principles, 24 families).
# Validated to 0 geometric collisions by fig3o.py.
W, H = 3160, 2360
TITLE_Y = 134
LEG_H = 190
HUB = (1580.0, 1080.0, 114)
FONT = {'FS': 15, 'LH': 19, 'ROW': 25, 'TS': 14, 'TLH': 17.5, 'CL1': 22, 'CL2': 15.5, 'HUB1': 28, 'HUB2': 15}
LABEL_LINES = {
    'ANTsX MERFISH-to-CCFv3 workflow': ['ANTsX MERFISH-CCFv3'],
    'Zhang MERFISH-to-Nissl-to-CCF workflow': ['Zhang MERFISH-CCF'],
    'Yamazaki functional-imaging-to-EASI-FISH workflow': ['Yamazaki EASI-FISH'],
    'IV-LDDMM / xIV-LDDMM': ['IV/xIV-LDDMM'],
    'MIIT (GreedyFHist)': ['MIIT (GreedyFHist)'],
}

CLASSES = {
    'Optimal transport':                 {'ang': -6,   'w0': 11, 'w1': 4.5, 'lab': (2680.0, 420.0),  'lal': 'left'},
    'Embedding matching':                {'ang': -68,  'w0': 9,  'w1': 4,   'lab': (1840.0, 165.0),  'lal': 'left'},
    'Image registration':                {'ang': -136, 'w0': 11, 'w1': 4,   'lab': (84.0, 140.0),    'lal': 'left'},
    'Point-set registration':            {'ang': 176,  'w0': 9,  'w1': 4,   'lab': (90.0, 1460.0),   'lal': 'left'},
    'Gaussian processes':                {'ang': 132,  'w0': 7,  'w1': 3.5, 'lab': (590.0, 1780.0),  'lal': 'left'},
    '3D graph models':                   {'ang': 96,   'w0': 8.5,'w1': 3.5, 'lab': (1150.0, 1965.0), 'lal': 'left'},
    'Neural fields & generative models': {'ang': 48,   'w0': 10.5,'w1': 4,  'lab': (2360.0, 1930.0), 'lal': 'left'},
}

FAMS = [
    # ---- Optimal transport (26: 3 families) ----
    {'cls': 'Optimal transport', 'title': 'Fused or Gromov–Wasserstein OT', 'tl': ['Fused or Gromov–', 'Wasserstein OT'],
     'mem': ['PASTE', 'PASTE2', 'RAFT-UP', 'MUSE', 'TOAST', 'MGW', 'SpaOT', 'GARDEN', 'moscot'],
     't': 0.42, 'node': (2090.0, 740.0), 'dir': 'E', 'R': 76, 'bulge': 0.25, 'stem': 24, 'tpos': 'top'},
    {'cls': 'Optimal transport', 'title': 'Spatiotemporal & generative OT', 'tl': ['Spatiotemporal &', 'generative OT'],
     'mem': ['DeST-OT', 'SOCS', 'GenOT', 'STORIES', 'SpaTrack', 'STIFT', 'stVCR'],
     't': 1.0, 'node': (2590.0, 930.0), 'dir': 'E', 'R': 82, 'bulge': 0.25, 'stem': 28, 'tpos': 'top'},
    {'cls': 'Optimal transport', 'title': 'OT on learned features or graphs', 'tl': ['OT on learned', 'features or graphs'],
     'mem': ['OT-knn', 'JADE', 'SPIRAL', 'OTVI', 'Graspot', 'MaskGraphene', '3d-OT', 'ST-GEARS', 'SpatialFuser', 'MINT'],
     't': 0.72, 'node': (2290.0, 1210.0), 'dir': 'E', 'R': 88, 'bulge': 0.28, 'stem': 26, 'tpos': 'bottom'},

    # ---- Embedding matching (13: 3 families) ----
    {'cls': 'Embedding matching', 'title': 'Graph embeddings matched directly', 'tl': ['Graph embeddings', 'matched directly'],
     'mem': ['SLAT', 'DGAE', 'stLVG', 'Sutura'],
     't': 0.36, 'node': (1760.0, 720.0), 'dir': 'E', 'R': 56, 'bulge': 0.2, 'stem': 18, 'tpos': 'bottom'},
    {'cls': 'Embedding matching', 'title': 'Embeddings, then non-rigid warp', 'tl': ['Embeddings, then', 'non-rigid warp'],
     'mem': ['CAST'],
     't': 0.66, 'node': (1510.0, 510.0), 'dir': 'W', 'R': 42, 'bulge': 0.14, 'stem': 14, 'tpos': 'top'},
    {'cls': 'Embedding matching', 'title': 'Embeddings, then rigid transform', 'tl': ['Embeddings, then', 'rigid transform'],
     'mem': ['STAligner', 'STAIR', 'GRASS', 'stMSA', 'SPACEL', 'AlignDG', 'INSPIRE', 'LLOKI'],
     't': 1.0, 'node': (1780.0, 390.0), 'dir': 'E', 'R': 76, 'bulge': 0.24, 'stem': 20, 'tpos': 'top'},

    # ---- Image registration (35: 6 families) ----
    {'cls': 'Image registration', 'title': 'Multi-omics & QC pipelines', 'tl': ['Multi-omics &', 'QC pipelines'],
     'mem': ['SpatialMETA', 'ACCREDIT', 'MAGPIE', 'PIVOT'],
     't': 0.22, 'node': (1270.0, 935.0), 'dir': 'W', 'R': 58, 'bulge': 0.2, 'stem': 18, 'tpos': 'bottom'},
    {'cls': 'Image registration', 'title': 'Learned features or RL warps', 'tl': ['Learned features', 'or RL warps'],
     'mem': ['STaCker', 'ELD', 'SPOmiAlign', 'COAST', 'STAlign-DRL'],
     't': 0.44, 'node': (920.0, 865.0), 'dir': 'W', 'R': 58, 'bulge': 0.22, 'stem': 18, 'tpos': 'bottom'},
    {'cls': 'Image registration', 'title': 'Keypoints or classical registration', 'tl': ['Keypoints or classical', 'registration'],
     'mem': ['STIM', 'PHARAOH', 'VoltRon', 'THiRST', 'STUtility', 'MIIT (GreedyFHist)'],
     't': 0.34, 'node': (1260.0, 415.0), 'dir': 'W', 'R': 68, 'bulge': 0.22, 'stem': 20, 'tpos': 'top'},
    {'cls': 'Image registration', 'title': 'WSI & brain-atlas modules (Cohort I-B)', 'tl': ['WSI & brain-atlas', 'modules (Cohort I-B)'],
     'mem': ['VALIS', 'CODA (Kiemen)', 'DeepSlice', 'ABBA', 'DMC-BrainMap'],
     't': 0.72, 'node': (875.0, 365.0), 'dir': 'W', 'R': 62, 'bulge': 0.2, 'stem': 18, 'tpos': 'top'},
    {'cls': 'Image registration', 'title': 'Dedicated workflows (Cohort I-W)', 'tl': ['Dedicated workflows', '(Cohort I-W)'],
     'mem': ['ANTsX MERFISH-to-CCFv3 workflow', 'Zhang MERFISH-to-Nissl-to-CCF workflow',
             'Yamazaki functional-imaging-to-EASI-FISH workflow', 'SCALPEL', 'SMINT', 'SMIntegration', 'SMOx', 'Mask2SC'],
     't': 0.86, 'node': (485.0, 385.0), 'dir': 'W', 'R': 74, 'bulge': 0.24, 'stem': 22, 'tpos': 'top'},
    {'cls': 'Image registration', 'title': 'Diffeomorphic & SPM fields', 'tl': ['Diffeomorphic &', 'SPM fields'],
     'mem': ['STalign', 'CODA (Tan)', 'spAlignDE', 'IV-LDDMM / xIV-LDDMM', 'GALA', 'Space-map', 'SpatialSPM'],
     't': 1.0, 'node': (475.0, 715.0), 'dir': 'W', 'R': 72, 'bulge': 0.25, 'stem': 22, 'tpos': 'bottom'},

    # ---- Point-set registration (15: 4 families) ----
    {'cls': 'Point-set registration', 'title': 'Learned features or foundation warps', 'tl': ['Learned features or', 'foundation warps'],
     'mem': ['GEASO', 'Loki Align'],
     't': 0.28, 'node': (1210.0, 1235.0), 'dir': 'W', 'R': 48, 'bulge': 0.18, 'stem': 14, 'tpos': 'bottom'},
    {'cls': 'Point-set registration', 'title': 'Topology & spatial containers', 'tl': ['Topology & spatial', 'containers'],
     'mem': ['TRU-FACT', 'SAME', 'SpatialData', 'SpaMTP', 'SpatialVista'],
     't': 0.52, 'node': (915.0, 1265.0), 'dir': 'W', 'R': 56, 'bulge': 0.2, 'stem': 16, 'tpos': 'bottom'},
    {'cls': 'Point-set registration', 'title': 'Point matching, then rigid/affine fit', 'tl': ['Point matching, then', 'rigid/affine fit'],
     'mem': ['SANTO', 'MAPS', 'sc3D'],
     't': 0.78, 'node': (595.0, 1285.0), 'dir': 'W', 'R': 52, 'bulge': 0.2, 'stem': 16, 'tpos': 'bottom'},
    {'cls': 'Point-set registration', 'title': 'Probabilistic & sparse non-rigid', 'tl': ['Probabilistic & sparse', 'non-rigid point-set'],
     'mem': ['Spateo', 'DIME', 'DET', 'GMSA', 'SpaReg'],
     't': 1.0, 'node': (355.0, 1110.0), 'dir': 'W', 'R': 60, 'bulge': 0.22, 'stem': 16, 'tpos': 'top'},

    # ---- Gaussian processes (5: 1 family) ----
    {'cls': 'Gaussian processes', 'title': 'GP, Bayesian & spatial-kernel fields', 'tl': ['GP, Bayesian &', 'spatial-kernel fields'],
     'mem': ['GPSA', 'Eggplant', 'stVGP', 'Splotch', 'SpaDecoder'],
     't': 1.0, 'node': (900.0, 1615.0), 'dir': 'W', 'R': 60, 'bulge': 0.2, 'stem': 18, 'tpos': 'bottom'},

    # ---- 3D graph models (11: 3 families) ----
    {'cls': '3D graph models', 'title': '3D graphs with built-in alignment', 'tl': ['3D graphs with', 'built-in alignment'],
     'mem': ['STMSC', 'STRATA', 'SpaCross'],
     't': 0.42, 'node': (1465.0, 1460.0), 'dir': 'W', 'R': 50, 'bulge': 0.18, 'stem': 14, 'tpos': 'bottom'},
    {'cls': '3D graph models', 'title': '3D graph imputation or deconvolution', 'tl': ['3D graph imputation', 'or deconvolution'],
     'mem': ['STitch3D', 'Spa3D', 'ASIGN'],
     't': 0.72, 'node': (1330.0, 1730.0), 'dir': 'W', 'R': 54, 'bulge': 0.2, 'stem': 16, 'tpos': 'bottom'},
    {'cls': '3D graph models', 'title': 'Multi-slice 3D domain & graph models', 'tl': ['Multi-slice 3D domain', '& graph models (II-B)'],
     'mem': ['STAGATE', 'SpaBatch', 'RGAST', 'SpatialLeiden', 'BiGATAE'],
     't': 1.0, 'node': (1580.0, 1830.0), 'dir': 'E', 'R': 64, 'bulge': 0.22, 'stem': 20, 'tpos': 'bottom'},

    # ---- Neural fields & generative models (25: 4 families) ----
    {'cls': 'Neural fields & generative models', 'title': 'Histology-guided 3D reconstruction', 'tl': ['Histology-guided 3D', 'reconstruction'],
     'mem': ['Spaceland', 'Histo3D-MO', 'ST-DAI', 'STEP', 'Mushroom'],
     't': 0.34, 'node': (1960.0, 1275.0), 'dir': 'E', 'R': 56, 'bulge': 0.2, 'stem': 16, 'tpos': 'top'},
    {'cls': 'Neural fields & generative models', 'title': 'Implicit neural coordinate fields', 'tl': ['Implicit neural', 'coordinate fields'],
     'mem': ['UniST', 'SINTER3D', 'HoloGene', 'NTF', 'HIM-INR', 'INST-Align'],
     't': 0.56, 'node': (2180.0, 1550.0), 'dir': 'E', 'R': 66, 'bulge': 0.22, 'stem': 20, 'tpos': 'top'},
    {'cls': 'Neural fields & generative models', 'title': '3D diffusion & flow matching', 'tl': ['3D diffusion &', 'flow matching'],
     'mem': ['isoST', 'HoloTea', 'DeepSpatial', 'HORIZON', 'SpatialZ', 'C2-STi', 'STADiffuser'],
     't': 0.78, 'node': (1930.0, 1750.0), 'dir': 'E', 'R': 70, 'bulge': 0.24, 'stem': 20, 'tpos': 'bottom'},
    {'cls': 'Neural fields & generative models', 'title': 'Generative 3D tissue synthesis', 'tl': ['Generative 3D', 'tissue synthesis'],
     'mem': ['STAGE', 'FEAST', 'STITCH', 'MIMYR', 'MORPHE', 'VORTEX', 'X-Pression'],
     't': 1.0, 'node': (2540.0, 1680.0), 'dir': 'E', 'R': 72, 'bulge': 0.24, 'stem': 22, 'tpos': 'bottom'},
]
