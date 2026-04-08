import sqlite3
from flask import Flask, jsonify, request 
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/drugs')
def get_drugs():
    medical_condition = request.args.get('condition')
    try:
        conn = sqlite3.connect('medicines_db.sqlite')
        cursor = conn.cursor()

        if medical_condition:
            cursor.execute("SELECT DISTINCT drugName FROM Symptoms WHERE condition = ?", (medical_condition,))
            rows = cursor.fetchall()
            drug_names = [row[0] for row in rows]
            if drug_names:
                drugs = []
                for drug_name in drug_names:
                    cursor.execute("SELECT * FROM drugs WHERE drug_name = ?", (drug_name,))
                    drug_row = cursor.fetchone()
                    if drug_row:
                        drug = {
                            'drug_name': drug_row[0],
                            'medical_condition': drug_row[1],
                            'side_effects': drug_row[2].split(';') if drug_row[2] else [],
                            'generic_name': drug_row[3],
                            'brand_names': drug_row[4].split(';') if drug_row[4] else [],
                            'activity': drug_row[5],
                            'rx_otc': drug_row[6],
                            'pregnancy_category': drug_row[7],
                            'csa': drug_row[8],
                            'alcohol': drug_row[9],
                            'rating': drug_row[10],
                            'no_of_reviews': drug_row[11],
                            'drug_link': drug_row[12],
                            'medical_condition_url': drug_row[13]
                        }
                        
                        drug['consult_doctor'] = (
                            drug['pregnancy_category'] in ['D', 'X'] or
                            drug['csa'] in ['2', '3', '4'] or  
                            drug['alcohol'] == 'X'
                        )

                        drugs.append(drug)
                cursor.close()
                conn.close()
                return jsonify(drugs)
            else:
                return jsonify({'message': 'No drugs found for the given medical condition.'}), 404
        else:
            return jsonify({'message': 'Please provide a medical condition.'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/unique_medical_conditions')
def get_unique_medical_conditions():
    try:
        conn = sqlite3.connect('medicines_db.sqlite')
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT medical_condition FROM drugs')
        rows = cursor.fetchall()
        medical_conditions = list(set(row[0] for row in rows))
        cursor.close()
        conn.close()
        return jsonify(medical_conditions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/unique_symptoms_conditions')
def get_unique_symptoms_conditions():
    try:
        conn = sqlite3.connect('medicines_db.sqlite')
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT condition FROM Symptoms WHERE condition IS NOT NULL AND condition != ""')
        rows = cursor.fetchall()
        unique_conditions = [row[0].replace('</span>', '') for row in rows if row[0]]
        cursor.close()
        conn.close()
        return jsonify(unique_conditions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
