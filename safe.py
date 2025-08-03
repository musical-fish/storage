import sqlite3
import sympy
import cs50
from helper import *

# Instructions on sympy found at:https://www.youtube.com/watch?v=HV5sVjuuHQY&list=PLSE7WKf_qqo1T5VV1nqXTj2iNiSpFk72T&index=2
# Various small pieces of advice on terminal commands and SQL recieved from ddb


# connects python variable to SQL database
db = cs50.SQL("sqlite:///mass_balance_streams.db")


half_range = 2
full_range = 4

# Resets both SQL tables
reset_table("Equations")
reset_table("Streams")
reset_table("Variables")

# Takes in Number of Streams
# argument debugged with ddb
streams_number = int(specific_input("How many streams does your system have (whole number please)", ['1','2','3','4','5','6','7','8','9','10']))


# Repeats for each stream
for x in range (streams_number):

# takes in Stream Direction
    direction_prompt = f"is stream {x+1} an input stream? (True/False)"
    is_input = specific_input(direction_prompt, ["True", "true", "False", "false"])
    # idea for boolean input given by ddb
    if is_input.lower() == "true":
        is_input = True
    else:
        is_input = False


# Takes in Number of Materials
# Argument debugged with ddb
    materials_number_prompt = f"How many materials does stream {x+1} have (whole number please)"
    materials_number = int(specific_input(materials_number_prompt, ['1','2','3','4','5','6','7','8','9','10']))

# Takes in and Records Mass of Stream
    mass = curated_input("What is the mass of the stream?", float, int)
    mass_insertion_prompt = f"INSERT INTO Streams (Mass) VALUES (?)"
    db.execute(mass_insertion_prompt, (mass))


# Records Totals of Streams in Equations
# SQL INSERT INTO syntax clarified by ddb
    if is_row_blank_check("Equations", "id=1") == True:
        if is_input == True:
            db.execute("INSERT INTO Equations (Stream1, Fraction1, Material) VALUES (?,1,'total')", (x+1))
        else:
            db.execute("INSERT INTO Equations (Stream3, Fraction3, Material) VALUES (?,1,'total')", (x+1))
    else:
        if is_input == True:
            for i in range (half_range):
                # Syntax clarified with ddb
                if is_cell_blank_check("Equations", f"Stream{i+1}", "id=1") == True:
                    Equations_insertion_query = (f"UPDATE Equations SET Stream{i+1} = ?, Fraction{i+1} = 1 WHERE id = 1")
                    db.execute(Equations_insertion_query, (x+1))
                    break
        if is_input == False:
            for i in range (half_range,full_range):
                if is_cell_blank_check("Equations", f"Stream{i+1}", "id=1") == True:
                    Equations_insertion_query = (f"UPDATE Equations SET Stream{i+1} = ?, Fraction{i+1} = 1 WHERE id = 1")
                    db.execute(Equations_insertion_query, (x+1))
                    break

    for i in range(materials_number):
        # Record material and fraction in Streams
        material_name = (input(f"What is the name of Material {i+1} in Stream {x+1}?")).lower()
        fraction_of_material = curated_input(f"What is the mass-fraction of {material_name} in Stream {x+1}?", float, int)
        streams_query = (f"UPDATE Streams SET Material{i+1} = ?, Fraction{i+1} = ? WHERE id= ?")
        db.execute(streams_query, material_name, fraction_of_material, x+1)

        # Record Material, Stream, and Fraction, in Equations
        if is_row_blank_check("Equations", f"Material = '{material_name}'") == True:
            if is_input == True:
                db.execute(f"INSERT INTO Equations (Material, Stream1, Fraction1) VALUES (?,?,?)", material_name, f"{x+1}", fraction_of_material)
            else:
                db.execute(f"INSERT INTO Equations (Material, Stream3, Fraction3) VALUES (?,?,?)", material_name, f"{x+1}", fraction_of_material)
        else:
            if is_input == True:
                for i in range (half_range):
                    # SQL syntax clarified by ddb (single-quotes added around value)
                    if is_cell_blank_check("Equations", f"Stream{i+1}", f"Material = '{material_name}'") == True:
                        Equations_update_query = (f"UPDATE Equations SET Stream{i+1} = ?, Fraction{i+1} = ? WHERE Material = ?")
                        db.execute(Equations_update_query, x+1, fraction_of_material, material_name)
                        break
            else:
                for i in range (half_range,full_range):
                    if is_cell_blank_check("Equations", f"Stream{i+1}", f"Material = '{material_name}'") == True:
                        Equations_update_query = (f"UPDATE Equations SET Stream{i+1} = ?, Fraction{i+1} = ? WHERE Material = ?")
                        db.execute(Equations_update_query, x+1, fraction_of_material, material_name)
                        break


Equations_table = db.execute("SELECT * FROM Equations")
Streams_table = db.execute("Select * FROM Streams")

# Completes a Degree Of Freedom analysis on the material balance
# COUNT syntax taken from https://cs50.harvard.edu/x/2022/notes/7/
num_equations = (((db.execute("SELECT COUNT (*) FROM Equations"))[0]['COUNT (*)'])-1)
num_streams_with_non_mass_unknowns = (db.execute("SELECT COUNT (*) FROM Streams WHERE Fraction1 = -1 OR Fraction2 = -1 OR Fraction3 = -1 OR Fraction4 = -1"))[0]['COUNT (*)']
num_unknowns = (-(num_streams_with_non_mass_unknowns))
for i in range (len(Streams_table)):
    if does_cell_contain_check('Streams', "Mass", f'id={i+1}',-1.0) == True:
        num_unknowns += 1
    for j in range(full_range):
        if does_cell_contain_check('Streams', f"Fraction{j+1}", f'id={i+1}',-1.0) == True:
            num_unknowns += 1

# Prints the result of the DOF analysis
# exit function syntax found at: https://www.freecodecamp.org/news/python-exit-how-to-use-an-exit-function-in-python-to-stop-a-program/
degrees_of_freedom = num_unknowns - num_equations
if degrees_of_freedom > 0:
    print("Your system is underdefined")
    sys.exit(1)
elif degrees_of_freedom == 0:
    print("Your system is solveable")
else:
    print("Your system is overdefined")
    sys.exit(1)

#-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
terms_positive = []
terms_negative = []
list_of_equations = []
current_equation_positive_terms = []
current_equation_negative_terms = []
used_variables = []



# Initialises sympy objects
# smbols syntax clarified, and lines debugged with ddb
a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u, v, w, x, y, z = sympy.symbols ('a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p,q,r,s,t,u,v,w,x,y,z')
A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z = sympy.symbols ('A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X,Y,Z')

# Initialises dictionary to connect SQL entries to sympy objects of same name
# variable_dict = {'a': a, 'b': b, 'c': c, 'd': d, 'e': e, 'f': f, 'g': g, 'h': h, 'i': i, 'j': j, 'k': k, 'l': l, 'm': m, 'n': n, 'o': o, 'p': p, 'q': q, 'r': r, 's': s, 't': t, 'u': u, 'v': v, 'w': w, 'x': x, 'y': y, 'z':z, 'A': A, 'B': B, 'C': C, 'D': D, 'E': E, 'F': F, 'G': G, 'H': H, 'I': I, 'J': J, 'K': K, 'L': L, 'M': M, 'N': N, 'O': O, 'P': P, 'Q': Q, 'R': R, 'S': S, 'T': T, 'U': U, 'V': V, 'W': W, 'X': X, 'Y': Y, 'Z': Z}
# Initialises List of variables and index tracker thereof, to keep track of which variables have been used
variable_index_lower = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
variable_index_upper = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
variable_tracker_lower = -1
variable_tracker_higher = -1

# This next section builds the equation for total masses
for i in range(full_range):
    stream_selection_query = f"SELECT Stream{i+1} FROM Equations WHERE id = 1"
    stream = (db.execute(stream_selection_query))[0][f'Stream{i+1}']
    if stream == None:
        continue
    mass_selection_query = f"SELECT Mass FROM Streams WHERE id = ?"
    mass = (db.execute(mass_selection_query, stream))[0]['Mass']

    if mass != -1:
        current_mass = mass
        is_mass_known = True

    else:
        if (is_row_blank_check('Variables', f'Source_row = {stream} AND Source_column = Mass')) == True:
            variable_tracker_upper += 1
            current_mass_variable = variable_index_upper[variable_tracker_upper]
            variable_insertion_query = f"INSERT INTO Variables (Source_table, Source_row, Source_column, Variable) VALUES (Streams, {stream}, Mass, {current_mass_variable})"
            db.execute(variable_insertion_query)
            used_variables.append(current_mass_variable)
        else:
            current_mass_variable = (db.execute("SELECT Variable FROM Variables WHERE Source_row = ? AND Source_column = Mass", stream))[0]['Variable']
            current_mass = current_mass_variable

        current_term = f"({current_mass})"
        if i < half_range:
            positive_terms.append(current_term)
        else:
            negative_terms.append(current_term)

    while len(positive_terms) < half_range:
        positive_terms.append("0")
    while len(negative_terms) < half_range:
        negative_terms.append("0")

    current_equation = f"{positive_terms[0]}+{positive_terms[1]}+{negative_terms[0]}+{negative_terms[1]}"
    positive_terms.clear()
    negative_terms.clear()
    list_of_equations.append(current_equation)




# This next section builds the equations for each material
# Loops over each Material's equation
for x in range(1,num_equations):

    material_name_query = f"SELECT Material FROM Equations WHERE id = {x+1}"
    material_name = ((db.execute(material_name_query))[0]['Material'])

    # Loops over each Stream-Fraction pair in Material Equation
    for i in range(full_range):
        stream_query = f"Select Stream{i+1} FROM Equations WHERE Material = {material_name}"
        fraction_query = f"Select Fraction{i+1} FROM Equations WHERE Material = {material_name}"

    # Assigns the values of the Stream-Fraction pair
        stream = ((db.execute(Stream_query))[0][f"Stream{i+1}"])
        fraction = ((db.execute(Fraction_query))[0][f"Fraction{i+1}"])
        mass_of_stream_query = f"SELECT Mass FROM Streams WHERE id = {Stream}"
        mass_of_stream = ((db.execute(mass_of_stream_query))[0]['Mass'])
    # Continues the loop unless the stream-fraction pair has values recorded
        if stream == None:
            continue

    # If fraction is known, assigns the numeric value
        if fraction != -1:
            current_fraction = fraction
            is_fraction_known = True

    # If fraction is unknown, assigns a variable to the unknown fraction, and records the variable and the cell which to which it refers in the Variables table
        else:
            for j in range(full_range):
                if does_cell_contain_check('Streams', f'Material{j+1}', f'WHERE id = {i+1}', material_name) == True:
                    source_column_name = f'Fraction{j+1}'
            variable_tracker_lower += 1
            current_fraction_variable = variable_index_lower[variable_tracker_lower]
            used_variables.append(current_fraction_variable)
            variable_insertion_query = f"INSERT INTO Variables (Source_table, Source_row, Source_column, Variable) VALUES (Streams, {stream}, Fraction{j+1}, {current_fraction_variable})"
            db.execute(variable_insertion_query)

            current_fraction = current_fraction_variable
            is_fraction_known = False

    # If mass of stream is known, assigns the numeric value
        if mass_of_stream != -1:
            current_mass = mass
            is_mass_known = True

     # If fraction is unknown, assigns a variable to the unknown fraction, and records the variable and the cell which to which it refers in the Variables table
        else:

            if (is_row_blank_check('Variables', f'Source_row = {stream} AND Source_column = Mass')) == True:
                variable_tracker_upper += 1
                current_mass_variable = variable_index_upper[variable_tracker_upper]
                variable_insertion_query = f"INSERT INTO Variables (Source_table, Source_row, Source_column, Variable) VALUES (Streams, {stream}, Mass, {current_mass_variable})"
                db.execute(variable_insertion_query)
                used_variables.append(current_mass_variable)
            else:
                current_mass_variable = (db.execute("SELECT Variable FROM Variables WHERE Source_row = ? AND Source_column = Mass", stream))[0]['Variable']
            current_mass = current_mass_variable
            is_mass_known = False

        current_term = f"({current_fraction} * {current_mass})"
        if i < half_range:
            positive_terms.append(current_term)
        else:
            negative_terms.append(current_term)

    while len(positive_terms) < half_range:
        positive_terms.append("0")
    while len(negative_terms) < half_range:
        negative_terms.append("0")

    #IMPORTANT: Note to self: this has to be adjusted for full range
    current_equation = f"{positive_terms[0]}+{positive_terms[1]}+{negative_terms[0]}+{negative_terms[1]}"
    positive_terms.clear()
    negative_terms.clear()
    list_of_equations.append(current_equation)


# Goes through each stream and creates equations based on the fact that fractions must add up to 1.
for i in range(streams_number):
    for j in range(full_range):
        fraction_selectin_query = f"SELECT Fraction{j+1} FROM Equations WHERE id = ?"
        fraction = db.execute(fraction_selection_query, (i+1))[0][f'Fraction{j+1}']
        if fraction == None:
            continue

        if fraction != -1:
            current_fraction = fraction
            is_fraction_known = True

        else:
            current_fraction_variable = (db.execute("SELECT Variable FROM Variables WHERE Source_row = ? AND Source_column = ?", streams_number+1, f'Fraction{j+1}'))[0]['Variable']
            current_fraction = current_fraction_variable

        current_terms = f"({current_fraction})"
        positive_terms.append(current_term)

    while len(positive_terms) < full_range:
        positive_terms.append("0")

    current_equation = f"{positive_terms[0]}+{positive_terms[1]}+{positive_terms[2]}+{positive_terms[3]} - 1"
    positive_terms.clear()
    list_of_equations.append(current_equation)




for i in range(len(list_of_equations)):
    list_of_equations[i+1] = sympy.sympify(list_of_equations[i+1])

for i in range(len(used_variables)):
    used_variables[i+1] = sympy.sympify(used_variables[i+1])

# Finds unknown values by solving all equations
if len(list_of_equations) == 1:
    solutions = sympy.solve([list_of_equations[0]], used_variables, dict=True)
elif len(list_of_equations) == 2:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1]], used_variables, dict=True)
elif len(list_of_equations) == 3:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2]], used_variables, dict=True)
elif len(list_of_equations) == 4:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3]], used_variables, dict=True)
elif len(list_of_equations) == 5:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3], list_of_equations[4]], used_variables, dict=True)
elif len(list_of_equations) == 6:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3], list_of_equations[4], list_of_equations[5]], used_variables, dict=True)
elif len(list_of_equations) == 7:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3], list_of_equations[4], list_of_equations[5], list_of_equations[6]], used_variables, dict=True)
elif len(list_of_equations) == 8:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3], list_of_equations[4], list_of_equations[5], list_of_equations[6], list_of_equations[7]], used_variables, dict=True)
elif len(list_of_equations) == 9:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3], list_of_equations[4], list_of_equations[5], list_of_equations[6], list_of_equations[7]], list_of_equations[8], used_variables, dict=True)
elif len(list_of_equations) == 10:
    solutions = sympy.solve([list_of_equations[0], list_of_equations[1], list_of_equations[2], list_of_equations[3], list_of_equations[4], list_of_equations[5], list_of_equations[6], list_of_equations[7]], list_of_equations[8], list_of_equations[9], used_variables, dict=True)
else:
    print ("length doesn't match")

print ("Streams before")
print (db.execute("SELECT * FROM STREAMS"))

# Updates the Streams table to fill in all found values
for i in range(len(used_variables)):
    stream_id_selection_query = f"SELECT Source_row FROM Variables WHERE Variable = ?"
    source_column_select_query = f"SELECT Source_column FROM Variables WHERE Variable = ?"
    stream_id = (db.execute(stream_id_selection_query, used_variables[i]))[0]['Source_row']
    selected_source_column = db.execute(source_column_selection_id)[0]['Source_column']
    variable_value_insertion_query = f"UPDATE Streams SET {selected_source_column} = ? WHERE id = ?"
    db.execute(variable_value_insertion_query, solution[sympy.sympify(used_variables[i])], stream_id)

print("Streams after")
print(db.execute("SELECT * FROM Streams"))
