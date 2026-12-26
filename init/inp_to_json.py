# Converts NASA thermo.inp into thermo.json

import json

# read the lines in the inp file
def read_lines(path):
    lines = []
    with open(path) as f:
        for line in f:
            if line.startswith("!"):
                continue
            clean = line.rstrip("\n") 
            lines.append(clean)
    return lines

# convert data to a floating point number
def to_float(text):
    text= text.replace("D", "E")
    return float(text)


# get the elements in a species, like {"C": 1.0, "H": 4.0}
def parse_elements(info_line):
    elements = {}
    for k in range(5):
        slot = info_line[10 + 8*k : 18 + 8*k]
        symbol = slot[0:2].strip()
        if symbol == "":
            continue
        elements[symbol] = float(slot[2:8])
    return elements


# parse a species in the inp file based on its formatting
#
# Species record in thermo.inp (2 + 3*n_ranges lines):
#
#    name line:  first word = name
#    info line:  [0:2] n_ranges  [10:50] elements  [50:52] phase  [52:65] molar mass  [65:80] h_ref
#
#    elements:   5 slots, 8 chars each:  [0:2] symbol  [2:8] number of atoms
#
#    h_ref is the enthalpy (J/mol) at t_ref (K):
#        n_ranges > 0:   t_ref is 298.15, so h_ref is the heat of formation
#        n_ranges = 0:   t_ref is on the next line [0:11], and there are no coefficients
#
#    per range:
#        header:   [0:11] t_min  [11:22] t_max
#        coef1:    a1-a5, 16 chars each
#        coef2:    a6 a7 [blank] b1 b2, 16 chars each
def parse_species(lines, start):
    name_line = lines[start]
    info_line = lines[start + 1]
    
    name = name_line.split()[0]
    n_ranges = int(info_line[0:2])
    phase = int(info_line[50:52])
    molar_mass = float(info_line[52:65])
    h_ref = float(info_line[65:80])
    t_ref = 298.15
    elements = parse_elements(info_line)
    
    ranges = []
    i = start + 2 
    for k in range(n_ranges): 
        header = lines[i]
        coef1  = lines[i + 1]
        coef2  = lines[i + 2]
    
        t_min = to_float(header[0:11])
        t_max = to_float(header[11:22])
    
        a1 = to_float(coef1[0:16])
        a2 = to_float(coef1[16:32])
        a3 = to_float(coef1[32:48])
        a4 = to_float(coef1[48:64])
        a5 = to_float(coef1[64:80])

        a6 = to_float(coef2[0:16])
        a7 = to_float(coef2[16:32])

        b1 = to_float(coef2[48:64])
        b2 = to_float(coef2[64:80])

        rng = {
            "t_min": t_min,
            "t_max": t_max,
            "a": [a1, a2, a3, a4, a5, a6, a7],
            "b": [b1, b2],
        }
        ranges.append(rng)
        i = i + 3 
    
    if n_ranges == 0:
        t_ref = to_float(lines[start + 2][0:11])
        i = start + 3
    
    species = {
        "name": name,
        "phase": phase,
        "molar_mass": molar_mass,
        "elements": elements,
        "t_ref": t_ref,
        "h_ref": h_ref,
        "ranges": ranges,
    }
    return species, i



# parse the whole file and throw warnings
def parse_all(lines):
    data = {}
    i = 2  
    section = "product"
    
    while i < len(lines):
        line = lines[i]
        if line.startswith("END PRODUCTS"):
            section = "reactant"
            i = i + 1
            continue
        if line.startswith("END REACTANTS"):
            break
    
        species, i = parse_species(lines, i)
        species["section"] = section
        name = species["name"]

        if name in data:
            existing = data[name]
            if (existing["phase"] == 0) == (species["phase"] == 0):
                existing["ranges"].extend(species["ranges"])
                continue
            else:
                name = name + "(L)"
                species["name"] = name
        
        data[name] = species

    return data

    
# write .json file
def write_json(data, path):
    with open(path, "w") as file:
        json.dump(data, file, indent=4)

# run 
lines = read_lines("init/thermo.inp")
data  = parse_all(lines)
write_json(data, "src/thermo.json")
print()
print("W R I T I N G   J S O N   F I L E")
print()
print("S P E C I E S   W R I T T E N :   ", len(data))
print()
print("T H A N K   Y O U")
