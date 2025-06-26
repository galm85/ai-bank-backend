from flask import Flask,jsonify,request;
from controllers import run_chat,save_user_to_state,update_user_login_status,get_dashboard_data;
from data import users;

app = Flask(__name__)


@app.route('/',methods=['GET'])
def get_demo():
    data = {"message":"this is my firstddd GET response","statusCode":200}
    return jsonify(data)


@app.route('/login',methods=['POST'])
def login():
    body = request.get_json()

    if not body or 'username' not in body or 'password' not in body:
        return jsonify({'message': "Missing username or password"}), 400

    username = body['username']
    password = body['password']
    

    user = next((u for u in users if u["username"] == username and u["password"] == password), None)
    if user:
        # reponse = save_user_to_state(user)
        reponse = update_user_login_status(user,'login')
        return jsonify({'message':f"welcome {user['name']}",'response':reponse}),200
    else:
        return jsonify({'message': "Invalid credentials"}), 401


@app.route('/logout',methods=['GET'])
def logout():
    response = update_user_login_status(None,'logout')
    return jsonify(response),200


@app.route('/dashboard',methods=['GET'])
def dashboard():
    response = get_dashboard_data()
    return jsonify(response)


@app.route('/user-input',methods=['POST'])
def user_input():
    body = request.get_json()
    user_input = body['input']

    if not user_input:
        return jsonify({"message":"Missing 'input' field in request"}) ,400
    
    try:
        response = run_chat(user_input)
        return jsonify({"response":response}),200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    
if __name__ == '__main__':
    app.run(debug=True)