// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import {Subcall} from "@oasisprotocol/sapphire-contracts/contracts/Subcall.sol";

/**
 * @title SubmissionEvaluator
 * @notice Simple contract to learn ROFL features with 3 transaction types
 */
contract SubmissionEvaluator {
    // Transaction types
    uint8 public constant TRX_TYPE_OPEN = 1;
    uint8 public constant TRX_TYPE_ROFL = 2;
    uint8 public constant TRX_TYPE_HELLO = 3;

    struct Submission {
        address submitter;
        string city;
        int256 a;
        int256 b;
        uint8 trx_type;
        uint256 timestamp;
        bool processed;
        int256 score;
    }

    struct HelloRequest {
        address submitter;
        string message;
        uint256 timestamp;
        bool responded;
    }

    uint256 public submissionCount;
    uint256 public helloRequestCount;

    mapping(uint256 => Submission) public submissions;
    mapping(uint256 => HelloRequest) public helloRequests;

    // ==================== Events ====================

    // Type 1: Open submission
    event OpenSubmissionReceived(
        uint256 indexed id,
        address indexed submitter,
        string city,
        int256 a,
        int256 b,
        uint8 indexed trx_type,
        uint256 timestamp
    );

    event OpenResultRecorded(
        uint256 indexed id,
        int256 score,
        address indexed recorder
    );

    // Type 2: ROFL submission
    event RoflSubmissionRequested(
        uint256 indexed id,
        address indexed submitter,
        string city,
        int256 a,
        int256 b,
        uint256 timestamp
    );

    event RoflEvaluationReceived(
        uint256 indexed id,
        int256 score,
        bytes21 roflAppId,
        address msgSender,
        uint256 timestamp
    );

    // Type 3: Hello world
    event HelloRequestReceived(
        uint256 indexed id,
        address indexed submitter,
        string message,
        uint256 timestamp
    );

    event HelloResponseReceived(
        uint256 indexed id,
        bytes21 roflAppId,
        address msgSender,
        uint256 timestamp
    );

    // Debug events
    event DebugROFLCall(
        string functionName,
        bytes21 roflAppId,
        address msgSender,
        uint256 blockNumber,
        uint256 timestamp
    );

    event ROFLAppIdNotFound(
        string functionName,
        address msgSender,
        uint256 timestamp
    );

    // ==================== Custom Errors ====================

    error InvalidSubmissionId(uint256 id);
    error InvalidHelloRequestId(uint256 id);
    error AlreadyProcessed(uint256 id);

    // ==================== Type 1: Open Submission ====================

    function openSubmission(
        string calldata city,
        int256 a,
        int256 b
    ) external returns (uint256) {
        uint256 id = submissionCount++;

        submissions[id] = Submission({
            submitter: msg.sender,
            city: city,
            a: a,
            b: b,
            trx_type: TRX_TYPE_OPEN,
            timestamp: block.timestamp,
            processed: false,
            score: 0
        });

        emit OpenSubmissionReceived(id, msg.sender, city, a, b, TRX_TYPE_OPEN, block.timestamp);

        return id;
    }

    function recordOpenResult(uint256 id, int256 score) external {
        if (id >= submissionCount) revert InvalidSubmissionId(id);

        Submission storage sub = submissions[id];
        if (sub.processed) revert AlreadyProcessed(id);

        sub.processed = true;
        sub.score = score;

        emit OpenResultRecorded(id, score, msg.sender);
    }

    // ==================== Type 2: ROFL Submission ====================

    function roflSubmission(
        string calldata city,
        int256 a,
        int256 b
    ) external returns (uint256) {
        uint256 id = submissionCount++;

        submissions[id] = Submission({
            submitter: msg.sender,
            city: city,
            a: a,
            b: b,
            trx_type: TRX_TYPE_ROFL,
            timestamp: block.timestamp,
            processed: false,
            score: 0
        });

        emit RoflSubmissionRequested(id, msg.sender, city, a, b, block.timestamp);

        return id;
    }

    function recordRoflResult(uint256 id, int256 score) external {
        if (id >= submissionCount) revert InvalidSubmissionId(id);

        Submission storage sub = submissions[id];
        if (sub.processed) revert AlreadyProcessed(id);

        // Get ROFL App ID from transaction metadata
        bytes21 roflAppId = Subcall.getRoflAppId();

        // Check if we got a valid (non-zero) App ID
        if (roflAppId == bytes21(0)) {
            emit ROFLAppIdNotFound("recordRoflResult", msg.sender, block.timestamp);
        }

        // Emit debug event to see what we get from ROFL transaction
        emit DebugROFLCall(
            "recordRoflResult",
            roflAppId,
            msg.sender,
            block.number,
            block.timestamp
        );

        sub.processed = true;
        sub.score = score;

        emit RoflEvaluationReceived(id, score, roflAppId, msg.sender, block.timestamp);
    }

    // ==================== Type 3: Hello World ====================

    function helloRequest(string calldata message) external returns (uint256) {
        uint256 id = helloRequestCount++;

        helloRequests[id] = HelloRequest({
            submitter: msg.sender,
            message: message,
            timestamp: block.timestamp,
            responded: false
        });

        emit HelloRequestReceived(id, msg.sender, message, block.timestamp);

        return id;
    }

    function helloResponse(uint256 id) external {
        if (id >= helloRequestCount) revert InvalidHelloRequestId(id);

        HelloRequest storage req = helloRequests[id];
        if (req.responded) revert AlreadyProcessed(id);

        // Get ROFL App ID from transaction metadata
        bytes21 roflAppId = Subcall.getRoflAppId();

        // Check if we got a valid (non-zero) App ID
        if (roflAppId == bytes21(0)) {
            emit ROFLAppIdNotFound("helloResponse", msg.sender, block.timestamp);
        }

        // Emit debug event to see what we get from ROFL transaction
        emit DebugROFLCall(
            "helloResponse",
            roflAppId,
            msg.sender,
            block.number,
            block.timestamp
        );

        req.responded = true;

        emit HelloResponseReceived(id, roflAppId, msg.sender, block.timestamp);
    }

    // ==================== View Functions ====================

    function getSubmission(uint256 id) external view returns (Submission memory) {
        if (id >= submissionCount) revert InvalidSubmissionId(id);
        return submissions[id];
    }

    function getHelloRequest(uint256 id) external view returns (HelloRequest memory) {
        if (id >= helloRequestCount) revert InvalidHelloRequestId(id);
        return helloRequests[id];
    }
}
