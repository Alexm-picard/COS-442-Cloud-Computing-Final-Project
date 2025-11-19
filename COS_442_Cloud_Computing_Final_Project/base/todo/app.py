import socket
from flask import Flask, request, render_template
import requests
import redis
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='templates')
cache = redis.Redis(host='redis', port=6379)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/todos', methods=['GET', 'POST'])
def get_todos():
    if request.method == 'POST':
        try:
            title = request.form.get('title')
            if not title:
                return render_template('index.html', 
                                    message='Title is required', 
                                    message_type='error')

            # Create the todo
            todo_response = requests.post('http://todo_count:5008/todo-count/todos', 
                                       data=f'title={title}')
            if todo_response.status_code != 201:
                return render_template('index.html', 
                                    message=f'Error creating todo: {todo_response.text}', 
                                    message_type='error')
                
            todo_id = todo_response.text.split(',')[0]  # Get ID from response

            # Set priority (optional)
            priority = request.form.get('priority')
            if priority:
                requests.post(f'http://priority:5006/priority/{todo_id}', 
                            data=f'level={priority}')

            # Set due date (optional)
            due_date = request.form.get('due_date')
            if due_date:
                requests.post(f'http://due_date:5005/due_date/{todo_id}', 
                            data=f'date={due_date}')

            return render_template('index.html', 
                                message=f'Todo created successfully with ID: {todo_id}', 
                                message_type='success')
        except Exception as e:
            return render_template('index.html', 
                                message=f'Error: {str(e)}', 
                                message_type='error')

    # GET method - Get todo information from all services
    try:
        logger.debug("Fetching todos from todo_count service")
        # Get all todos
        todos_response = requests.get('http://todo_count:5008/todo-count/todos')
        logger.debug(f"Todo response: {todos_response.status_code} - {todos_response.text}")
        
        if todos_response.status_code != 200:
            error_msg = f"Error from todo service: {todos_response.status_code} - {todos_response.text}"
            logger.error(error_msg)
            return error_msg, 500
            
        todos = todos_response.text.split('\n')  # Split by newlines to get list of todos
        logger.debug(f"Parsed todos: {todos}")
        
        result = []
        # For each todo, get its priority and due date
        for todo in todos:
            if not todo.strip():  # Skip empty lines
                continue
            todo_id = todo.split(',')[0]  # Get ID from comma-separated string
            logger.debug(f"Processing todo ID: {todo_id}")
            
            todo_info = f"ID:{todo_id}"
            
            # Get priority
            logger.debug(f"Fetching priority for todo {todo_id}")
            priority_response = requests.get(f'http://priority:5006/priority/{todo_id}')
            logger.debug(f"Priority response: {priority_response.status_code} - {priority_response.text}")
            
            if priority_response.status_code != 200:
                error_msg = f"Error from priority service: {priority_response.status_code} - {priority_response.text}"
                logger.error(error_msg)
                return error_msg, 500
            todo_info += f",Priority:{priority_response.text.strip()}"
            
            # Get due date
            logger.debug(f"Fetching due date for todo {todo_id}")
            due_date_response = requests.get(f'http://due_date:5005/due_date/{todo_id}')
            logger.debug(f"Due date response: {due_date_response.status_code} - {due_date_response.text}")
            
            if due_date_response.status_code != 200:
                error_msg = f"Error from due date service: {due_date_response.status_code} - {due_date_response.text}"
                logger.error(error_msg)
                return error_msg, 500
            todo_info += f",DueDate:{due_date_response.text.strip()}"
            
            result.append(todo_info)
        
        logger.debug(f"Final result: {result}")
        return '\n'.join(result)  # Return as newline-separated string
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg, 500

@app.route('/todos/<todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    try:
        # Delete from all services
        requests.delete(f'http://todo_count:5008/todo-count/todos/{todo_id}')
        requests.delete(f'http://priority:5006/priority/{todo_id}')
        requests.delete(f'http://due_date:5005/due_date/{todo_id}')
        return '', 204
    except Exception as e:
        return str(e), 500

@app.route('/test')
def test():
    return 'Hello World'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
