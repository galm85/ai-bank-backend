import boto3
from langchain_aws import ChatBedrock
from langchain_community.embeddings import BedrockEmbeddings

SERVICE_NAME = "bedrock-runtime"
REGION_NAME = "us-east-1"
MODEL_ID = "anthropic.claude-3-5-sonnet-20240620-v1:0"
EMBEDDING_MODEL_ID = "amazon.titan-embed-text-v1"

client = boto3.client(service_name=SERVICE_NAME, region_name=REGION_NAME)
bedrock_embedding = BedrockEmbeddings(model_id=EMBEDDING_MODEL_ID, client=client)
llm = ChatBedrock(model_id='anthropic.claude-3-5-sonnet-20240620-v1:0',client=client)
