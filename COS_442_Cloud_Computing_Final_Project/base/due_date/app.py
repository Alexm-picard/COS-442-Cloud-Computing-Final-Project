import socket
from flask import Flask, jsonify, request
import redis
from datetime import datetime

app = Flask(__name__)
cache = redis.Redis(host='redis', port=6379)

@app.route('/due_date/<todo_id>', methods=['GET'])
def get_due_date(todo_id):
    try:
        # Get due date from hash
        due_date = cache.hget('due_dates', todo_id)
        if not due_date:
            return jsonify({'date': None})
        return jsonify({'date': due_date.decode()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/due_date/<todo_id>', methods=['POST'])
def set_due_date(todo_id):
    try:
        data = request.get_json()
        if not data or 'date' not in data:
            return jsonify({'error': 'Due date is required'}), 400

        # Validate date format (assuming ISO format: YYYY-MM-DD)
        try:
            datetime.strptime(data['date'], '%Y-%m-%d')
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400

        # Store due date in hash
        cache.hset('due_dates', todo_id, data['date'])
        return jsonify({'date': data['date']}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/due_date/<todo_id>', methods=['DELETE'])
def delete_due_date(todo_id):
    try:
        # Remove from hash
        cache.hdel('due_dates', todo_id)
        return '', 204
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
