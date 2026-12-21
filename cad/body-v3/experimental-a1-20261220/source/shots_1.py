shot(P, I, "front", (1, -1.25, -.55), focus=(39.5, 70, 108), height=400)
shot(P, I, "rear", (-1, 1.2, -.75), hide=X+HD, focus=(39.5, 62, 30), height=290)
shot(P, I, "side", (1, 0, -.02), hide=X, focus=(39.5, 70, 108), height=370)
shot(P, I, "mast", (.75, -1, -.6), only=("Spine", "Mast_Lock", "Lock_Shoe", "S_Mast", "I_Mast", "H_Mast_Tube", "Speaker", "Front_Panel", "S_Speaker", "I_Speaker"), moves={"Front_Panel": (0, 42, 0), "Speaker_Box": (0, 62, 0), "Speaker": (0, 28, 0), "Speaker_Strap": (0, -16, 0), "S_Speaker": (0, -8, 0), "I_Speaker": (0, 52, 0), "Lock_Shoe": (0, 0, 24), "S_Mast_lock_screw": (0, 26, 0)}, focus=(39.5, 110, 62), height=170)
