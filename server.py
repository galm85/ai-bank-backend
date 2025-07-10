from flask import Flask,jsonify,request;
from controllers import run_chat,get_dashboard_data,auth_user;
from data import users;
from flask_cors import CORS

app = Flask(__name__)
CORS(app)



@app.route('/user',methods=['GET'])
def get_user_data():
    user_id = request.args.get('user_id')
    user = auth_user(user_id)
    if user:
        return jsonify(user)
    return jsonify({'message':'user not exist'})



@app.route('/login',methods=['POST'])
def login():
    body = request.get_json()
    if not body or 'username' not in body or 'password' not in body:
        return jsonify({'message': "Missing username or password"}), 400

    username = body['username']
    password = body['password']
    
    user = next((u for u in users if u["username"] == username and u["password"] == password), None)
    if user:
        return jsonify(user),200
    else:
        return jsonify({'message': "Invalid credentials"}), 401



@app.route('/dashboard',methods=['GET'])
def dashboard():
    user_id = request.args.get('user_id')
    user = auth_user(user_id)
    if not user:
        return jsonify({'message':'משתמש לא קיים'})
   
    response = get_dashboard_data(user)
    
    return jsonify(response)



@app.route('/user-input',methods=['POST'])
def user_input():
    body = request.get_json()
    user_input = body['input']
    user_id = body['user_id']

    user = auth_user(user_id)
    if not user:
        return jsonify({"message":"User do not exist"}) ,400
    if not user_input:
        return jsonify({"message":"Missing 'input' field in request"}) ,400
    
    try:
        response = run_chat(user_input,user)
        return jsonify({"response":response}),200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    
if __name__ == '__main__':
    app.run(debug=True)