
pragma solidity ^0.8.0;

contract EquipmentTracker {

    struct Equipment {
        uint256 id;
        string name;
        string serialNo;
        string mfgDate;
        string providerName;
        uint256 warrantyYears;
        string nextMaintenanceDate;
        string currentOwner;      // "manufacturer", "rahul", "amit"
        bool onSale;
        bool warrantyVoid;
        bool exists;
    }

    struct HistoryEvent {
        string eventType;         // CREATED, TRANSFER, SERVICE_VERIFIED", SERVICE_UNVERIFIED
        string actorName;         
        string details;          
        string timestamp;
    }

    struct RequestItem {
        uint256 reqId;
        uint256 equipId;
        string reqType;          
        string requester;         
        string targetOwner;       
        string status;            
    }

    uint256 public equipmentCount = 0;
    uint256 public requestCount = 0;

    mapping(uint256 => Equipment) public equipments;
    mapping(uint256 => HistoryEvent[]) public equipmentHistory;
    mapping(uint256 => RequestItem) public requests;

    
    function createEquipment(
        string memory _name,
        string memory _serialNo,
        string memory _mfgDate,
        string memory _providerName,
        uint256 _warrantyYears,
        string memory _nextMaintenanceDate,
        bool _onSale,
        string memory _timestamp
    ) public returns (uint256) {
        equipmentCount++;
        equipments[equipmentCount] = Equipment(
            equipmentCount,
            _name,
            _serialNo,
            _mfgDate,
            _providerName,
            _warrantyYears,
            _nextMaintenanceDate,
            "manufacturer",
            _onSale,
            false,
            true
        );

        equipmentHistory[equipmentCount].push(
            HistoryEvent("CREATED", _providerName, "Manufactured & Registered", _timestamp)
        );
        return equipmentCount;
    }

    
    function toggleSale(uint256 _equipId) public {
        require(equipments[_equipId].exists, "Equipment does not exist");
        equipments[_equipId].onSale = !equipments[_equipId].onSale;
    }

    
    function createRequest(
        uint256 _equipId,
        string memory _reqType,
        string memory _requester,
        string memory _targetOwner
    ) public returns (uint256) {
        require(equipments[_equipId].exists, "Equipment does not exist");
        requestCount++;
        requests[requestCount] = RequestItem(
            requestCount,
            _equipId,
            _reqType,
            _requester,
            _targetOwner,
            "PENDING"
        );
        return requestCount;
    }

    // Target owner accepts or rejects request
    function respondRequest(
        uint256 _reqId,
        bool _accept,
        string memory _timestamp
    ) public {
        RequestItem storage req = requests[_reqId];
        require(
            keccak256(bytes(req.status)) == keccak256(bytes("PENDING")),
            "Request already processed"
        );

        if (!_accept) {
            req.status = "REJECTED";
            return;
        }

        req.status = "ACCEPTED";
        Equipment storage eq = equipments[req.equipId];

        if (keccak256(bytes(req.reqType)) == keccak256(bytes("BUY"))) {
            eq.currentOwner = req.requester;
            eq.onSale = false;
            equipmentHistory[req.equipId].push(
                HistoryEvent("TRANSFER", req.requester, "Ownership Transferred", _timestamp)
            );
        } else if (keccak256(bytes(req.reqType)) == keccak256(bytes("SERVICE_AUTH"))) {
            equipmentHistory[req.equipId].push(
                HistoryEvent(
                    "SERVICE_VERIFIED",
                    eq.providerName,
                    "Authorized Service Center Maintenance",
                    _timestamp
                )
            );
        }
       
    }

    // unal submits maintenance log after owner approves his request
    function addUnverifiedLog(
        uint256 _reqId,
        uint256 _equipId,
        string memory _repairman,
        string memory _workDetails,
        string memory _timestamp
    ) public {
        Equipment storage eq = equipments[_equipId];
        require(eq.exists, "Equipment does not exist");

        eq.warrantyVoid = true; // Automatic Warranty Void on unauthorized service
        equipmentHistory[_equipId].push(
            HistoryEvent("SERVICE_UNVERIFIED", _repairman, _workDetails, _timestamp)
        );

        if (_reqId > 0 && _reqId <= requestCount) {
            requests[_reqId].status = "COMPLETED";
        }
    }

    function getHistoryCount(uint256 _equipId) public view returns (uint256) {
        return equipmentHistory[_equipId].length;
    }

    function getHistoryItem(uint256 _equipId, uint256 _index)
        public
        view
        returns (
            string memory eventType,
            string memory actorName,
            string memory details,
            string memory timestamp
        )
    {
        HistoryEvent memory h = equipmentHistory[_equipId][_index];
        return (h.eventType, h.actorName, h.details, h.timestamp);
    }
}
