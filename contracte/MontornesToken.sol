// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";

// Moneda local de Montornès del Vallès (prototip del Treball de Recerca).
// Emet 1.000.000 de MONTO (18 decimals) a la cartera que desplega el contracte.
contract MontornesToken is ERC20 {
    constructor() ERC20("Montornes Token", "MONTO") {
        _mint(msg.sender, 1000000 * 10 ** decimals());
    }
}
