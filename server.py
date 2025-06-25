from flask import Flask,jsonify,request;
from controllers import run_agent;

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

    if not username or not password:
        return jsonify({'message':"missing username or password"}),500

    return jsonify({'message':f'welcome {username} '})


@app.route('/user-input',methods=['POST'])
def user_input():
    body = request.get_json()
    user_input = body['input']

    if not user_input:
        return jsonify({"message":"Missing 'input' field in request"}) ,400
    
    try:
        ai_response = run_agent(user_input)
        return jsonify({"response":ai_response}),200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    
if __name__ == '__main__':
    app.run(debug=True)