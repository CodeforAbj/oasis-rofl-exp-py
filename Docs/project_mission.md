# Main Mission
 1. To learn the features of Oasis Blockchain Ecosystem 
 2. To learn ROFL feature of oasis 
## How
    We will have 3 components 
    1. Smart contract on Sapphre testnet
        - This will store submission in private coming from anywhere
        - Store the result of Submission that will come from ROFL app
        - Emit Various events for debug 
        - Have custom errors
        - Multiple Types of functions to test different [cases](#cases)
        - To set of function for every feature one for Rofl one direct  
    2. A Rofl App deployed on testnet 
        - To interact with smart contract
        - Listen to smart contract events 
        - Use external api to something 
        - Some basic Logic calculations 
        - Send Debug Info somewhere using api

## Cases
    1. We use a random wallet to submit the result to record and observe all debug logs 
        - To handle this case we will have separate function in smart contract
        - Flow is we use a local script to send submission we call it open_submission identified by a variable trx_type = 1,then we will send the result to be recorded as well 
    2. Official ROfl listens to submission event only emitted in case rofl submission 
        - flow is we send submission called rofl_submission identified by a variable trx_type = 2 then event will be emitted and caught by rofl app then it will solve it and submit results
    3. A Hello world say back through Rofl 
        - third type of transaction is identified by a variable trx_type = 3 in which rofl will catch event and send hello transaction and recieving smart contract will emit another event with transaction setails coming from rofl 

## Event List 
    1. open_submission_recieved with indexer type 
        - when any wallet sends submisison and rofl wont act on it only manual record result
    2. rofl_submission_requested
        - rofl will listen for this to evaluate
    3. rofl_evaluation_recieved
        - ROFL when sends record result this event emits with all the details we can get from transactions like rofl app id (using oasis subcall.getRoflAppId()) and msg.sender for debug logs I want to see what exactly we receive from rofl
    4. Hello Events events like hello request recived and rofl will listen to it and answer with its app id using python client and get_rofl_app_id() type fn 
    5. An event when it will recieve the hello response from rofl app 