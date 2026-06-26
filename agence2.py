from flask import Flask, jsonify, request, render_template
import psycopg2
from psycopg2.extras import RealDictCursor
import uuid
import qrcode
import base64
from io import BytesIO
import os  # ← IMPORTANT : ajouté

app = Flask(__name__)

# === CONFIGURATION DES BASES ===
DB_CENTRAL = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME_CENTRAL', 'ticketline_central'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD_CENTRAL', 'postgres')
}

DB_AGENCE = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME_AGENCE', 'ticketline_agence2'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD_AGENCE', 'postgres')
}

def connect_central():
    return psycopg2.connect(**DB_CENTRAL)

def connect_agence():
    return psycopg2.connect(**DB_AGENCE)

# === ROUTE : Page d'accueil ===
@app.route('/')
def home():
    return render_template('index.html')

# === ROUTE : Liste des événements ===
@app.route('/events')
def get_events():
    conn = connect_central()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute('SELECT id, name, available_tickets FROM events;')
    events = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(events)

# === ROUTE : Achat de ticket ===
@app.route('/buy', methods=['POST'])
def buy_ticket():
    data = request.json
    event_id = data.get('event_id')

    if not event_id:
        return jsonify({'error': 'event_id requis'}), 400

    try:
        # 1. Connexion aux deux bases
        conn_central = connect_central()
        conn_agence = connect_agence()
        cur_central = conn_central.cursor(cursor_factory=RealDictCursor)
        cur_agence = conn_agence.cursor()

        # 2. Vérifier la disponibilité
        cur_central.execute('SELECT available_tickets FROM events WHERE id = %s;', (event_id,))
        event = cur_central.fetchone()
        if not event or event['available_tickets'] <= 0:
            return jsonify({'error': 'Plus de tickets disponibles'}), 400

        # 3. Mettre à jour le stock central (réservation)
        cur_central.execute('UPDATE events SET available_tickets = available_tickets - 1 WHERE id = %s;', (event_id,))
        conn_central.commit()

        # 4. Générer un code unique
        ticket_code = f"TICKET-{event_id}-{str(uuid.uuid4())[:8].upper()}"

        # 5. Enregistrer la vente locale
        cur_agence.execute(
            'INSERT INTO sales (event_id, ticket_code) VALUES (%s, %s);',
            (event_id, ticket_code)
        )
        conn_agence.commit()

        # 6. Générer QR code
        qr = qrcode.QRCode(version=1, box_size=4, border=2)
        qr.add_data(ticket_code)
        qr.make(fit=True)
        img = qr.make_image(fill='black', back_color='white')
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        qr_b64 = base64.b64encode(buffered.getvalue()).decode()

        # Fermer les connexions
        cur_central.close()
        cur_agence.close()
        conn_central.close()
        conn_agence.close()

        return jsonify({
            'success': True,
            'ticket_code': ticket_code,
            'qr_code': qr_b64,
            'message': 'Ticket acheté avec succès !'
        })

    except Exception as e:
        # Annuler en cas d'erreur (sécurité)
        if 'conn_central' in locals():
            conn_central.rollback()
        if 'conn_agence' in locals():
            conn_agence.rollback()
        return jsonify({'error': str(e)}), 500

# === LANCEMENT DU SERVEUR ===
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))  # ← Utilise la variable PORT
    app.run(debug=False, host='0.0.0.0', port=port)  # ← debug=False, host='0.0.0.0'