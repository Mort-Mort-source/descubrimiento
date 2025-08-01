from flask import Flask, jsonify, request
import time
import sys

app = Flask(__name__)

services = {}  

TIMEOUT = 15 

@app.route('/register', methods=['POST'])
def register_service():
    data = request.json
    name = data.get('name')
    ip = data.get('ip')

    if not name or not ip:
        return jsonify({'error': 'Nombre e IP son requeridas'}), 400
    services[name] = {'ip': ip, 'last_seen': time.time()}
    return jsonify({'status': 'Servicio registrado exitosamente', 'name': name, 'ip': ip})

@app.route('/heartbeat', methods=['GET'])
def heartbeat():
    data = request.json
    name = data.get('name')

    if name in services:
        services[name]['last_seen'] = time.time()
        return jsonify({'status': 'Heartbeat recibido para {}'.format(name)}), 200
    else:
        return jsonify({'error': 'Servicio no encontrado'}), 404


@app.route('/services', methods=['GET'])
def all_services():
    now = time.time()
    active = {
        name: info ['ip']
        for name, info in services.items()
        if now - info['last_seen'] < TIMEOUT
    }
    return jsonify(active)

@app.route('/services/<name>', methods=['GET'])
def get_service_by_name(name):
    now = time.time()
    if name in services and now - services[name]['last_seen'] < TIMEOUT:
        active = {
            'name': name,
            'ip': services[name]['ip'],
            'last_seen': round(now - services[name]['last_seen'], 2)
        }
        return jsonify(active)
    return jsonify({'error': 'Servicio no encontrado'}), 404





if __name__ == '__main__':
    if len(sys.argv) == 2:
        PORT = int(sys.argv[1])
        app.run(port=PORT)
    else:
        print("Uso: python discovery_server.py [PORT]")
    
    
   