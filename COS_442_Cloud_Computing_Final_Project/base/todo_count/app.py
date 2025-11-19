import socket
from flask import Flask, request
import redis
import uuid

app = Flask(__name__)
cache = redis.Redis(host='redis', port=6379)

def get_todo_list():
    # Get the set of todo IDs
    todo_ids = cache.smembers('todos')
    todos = []
    for todo_id in todo_ids:
        todo_id = todo_id.decode()
        # Get all fields for this todo from the hash
        todo_data = cache.hgetall(f'todo:{todo_id}')
        if todo_data:
            # Convert bytes to strings and create dictionary
            todo = f"{todo_id},{todo_data[b'title'].decode()},{todo_data[b'completed'].decode()}"
            todos.append(todo)
    return '\n'.join(todos)

@app.route('/todo-count/todos', methods=['GET'])
def get_todos():
    try:
        todos = get_todo_list()
        return todos
    except Exception as e:
        return str(e), 500

@app.route('/todo-count/todos', methods=['POST'])
def create_todo():
    try:
        data = request.get_data().decode()
        if not data or 'title=' not in data:
            return 'Title is required', 400

        # Extract title from form data
        title = data.split('title=')[1].split('&')[0]
        todo_id = str(uuid.uuid4())
        
        # Store todo fields in a Redis hash
        cache.hset(f'todo:{todo_id}', 
                  mapping={
                      'title': title,
                      'completed': 'False'
                  })
        cache.sadd('todos', todo_id)

        return f"{todo_id},{title},False", 201
    except Exception as e:
        return str(e), 500

@app.route('/todo-count/todos/<todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    try:
        # Remove the hash and the ID from the set
        cache.delete(f'todo:{todo_id}')
        cache.srem('todos', todo_id)
        return '', 204
    except Exception as e:
        return str(e), 500

@app.route('/todo-count/todos/<todo_id>', methods=['PUT'])
def update_todo(todo_id):
    try:
        data = request.get_data().decode()
        if not data:
            return 'No data provided', 400

        # Check if todo exists
        if not cache.exists(f'todo:{todo_id}'):
            return 'Todo not found', 404

        # Update fields in the hash
        if 'title=' in data:
            title = data.split('title=')[1].split('&')[0]
            cache.hset(f'todo:{todo_id}', 'title', title)
        if 'completed=' in data:
            completed = data.split('completed=')[1].split('&')[0]
            cache.hset(f'todo:{todo_id}', 'completed', completed)

        # Get updated todo
        todo_data = cache.hgetall(f'todo:{todo_id}')
        return f"{todo_id},{todo_data[b'title'].decode()},{todo_data[b'completed'].decode()}"
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
