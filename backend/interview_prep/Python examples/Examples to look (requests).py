'''Notes:
*** You can use methods:
 * requests: (e.g. requests.get() / requests.post())     # more simple and secure. For
 * urllib.request: (urlopen() method, Request method)     # low-level library. Mostly fot HTTP URLs

*** urllib.request.urlopen('url.com', data=None, timeout=10, cafile=None, capath=None,
                       cadefault=False, context=None)
    !!! cafile/capath is a set of trusted CA certificates for HTTPS request
*** Data is coming firstly in bytes. You need to decode this data.
*** You can read all the data only once. When reading responce object for the 2nd time it'll return
    an empty string
*** Use context manager when calling urllib.request.urlopen OR block If-Except-Else-Finally and close
    the responce object in Finally block

'''

'''requests'''
# import requests
# from requests import HTTPError, ConnectionError
#
# class RunUrl():
#     def __init__.py(self, url):
#         self.url = url
#         self.responce = None
#     def run_url(self, param):
#         try:
#             self.responce = requests.get(self.url, params = param)
#             self.responce.raise_for_status()
#
#         except HTTPError as ex:
#             print(f'Exception has occured: {ex}')
#         except Exception as ex:
#             print(f'Unknown error: {ex}')
#         else:
#             print('Connected successfully')
#
#     def get_content(self, param=None):
#         print(self.responce.json())
#
#         # print(self.responce.json())
#
#
#
# url1 = "https://www.engineerspock.com/"
# url2 = "http://jsonplaceholder.typicode.com/comments"
# url3 = "https://httpbin.org/"
# wrong_url = "https://www.engineerspock.com/testtest"
#
# responce = RunUrl(url2)
# responce.run_url(param=b'postId=1')
# responce.get_content('PostId')
import http.client
import urllib.request


'''urllib.request'''
from urllib import request as request
from urllib.request import HTTPError

# url = 'https://httpbin.org/get'
# with request.urlopen('https://httpbin.org') as responce:    # responce object can be used as Context manager
#     try:
#         # print(responce.getcode())                         # (has methods geturl(), info() and getcode())
#
#         '''find out which charset is being used'''
#         charset = responce.headers.get_content_charset()
#
#         '''Reading the data'''
#         data = responce.read()
#         data.decode(charset)
#         # #read 50 bytes and then again 50
#         # data = responce.read(50)
#         # data = responce.read(50)
#         # print(data[:15])
#         # for str in responce:
#         #     print(str.decode('utf8'))
#     except HTTPError as err:
#         print(f'Error has occured {err.code}')
#         responce.close() #method to close HTTP Request. Better to use context manager OR block If-Except-Else-Finally(!)


'''Post Data'''
# urlp = 'https://httpbin.org/post'
# resp = requests.post(urlp, data='Hello')

'''Error Handling'''
'''Notes:
*** To understand the Error that has occured you need to read a Status code
*** If the responce code starts with 2 it's Successfull, e.g. 200, 201
*** if the status code is 404 or 500 it's HTTPError
*** 403 error means that server understands the request but can't process it.
*** 401 error is used when User need to log in OR do smth to gain access.
*** If URL is wrong or connection can't be made it's an URLError
*** If server is not responding, or ignoring specific requests or timeout has occured it's TimeoutError 

*** https://httpstat.us/*** is used to ensure that your application can process all differend status 
     codes, e.g. https://httpstat.us/200. Returns body and object.
'''
#
# #---get status code
# from urllib.error import URLError, HTTPError
# with urllib.request.urlopen('https://httpbin.org') as responce:
#     print(responce.getcode())
#
# #---catching specific errors
# try:
#     with urllib.request.urlopen('https://httpbin.org') as responce:
#         print(responce.read().decode('utf8'))
# except URLError as error:
#     print(error)
# except HTTPError as error:
#     print(error)
# except TimeoutError as error:
#     print('Request timed out')

'''SSL certificates handling
Notes:
*** You need to pass a 'context' param to urlopen to handle SSLCertificate error
*** [SSL: CERTIFICATE_VERIFY_FAILED] is a type of URLError
'''

#!!!!!EXAMPLE IS NOt WORKING
# import ssl
# import certifi #certifi is a set of certificates you can use instead of your system's collection
# from urllib.request import urlopen
#
# certifi_context = ssl.create_default_context(cafile=certifi.where()) #cafile is CA certificate for HTTPS request
# data = urlopen("https://sha384.badssl.com/", context=certifi_context)
# print(data.read().decode('utf8'))

'''Authenticated request
Notes: 
*** Receiving Error 401 UNAUTHORISED
*** Bearer token is one of the most commonly used
*** OAuth is more popular protocol. Accourding to it you recieve temporary token to access the web site
    and it expires in some time. 
    You need to perform a few requests between service and server to gain this token.
'''

# #Bearer token example
token = "abcdefghijklmnopqrstuvwxyz"
header = {
     "Authorization": f"Bearer {token}"
}
from urllib.request import Request
# data = requests.get('https://httpbin.org/bearer', headers=header)
# print(data.json())
data = Request('https://httpbin.org/bearer', headers=header)




