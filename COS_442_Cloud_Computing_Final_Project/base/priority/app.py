import socket
from flask import Flask, jsonify, request
import redis

app = Flask(__name__)
cache = redis.Redis(host='redis', port=6379)

@app.route('/priority/<todo_id>', methods=['GET'])
def get_priority(todo_id):
    try:
        # Get priority from hash
        priority = cache.hget('priorities', todo_id)
        if not priority:
            return jsonify({'level': 1})  # Default priority
        return jsonify({'level': int(priority)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/priority/<todo_id>', methods=['POST'])
def set_priority(todo_id):
    try:
        data = request.get_json()
        if not data or 'level' not in data:
            return jsonify({'error': 'Priority level is required'}), 400

        level = int(data['level'])
        if not 1 <= level <= 5:
            return jsonify({'error': 'Priority must be between 1 and 5'}), 400

        # Store priority in hash
        cache.hset('priorities', todo_id, level)
        return jsonify({'level': level}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/priority/<todo_id>', methods=['DELETE'])
def delete_priority(todo_id):
    try:
        # Remove from hash
        cache.hdel('priorities', todo_id)
        return '', 204
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
