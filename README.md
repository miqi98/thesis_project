# SMRTup

**SMRTup** (Shared Management of Radiation Treatment – Utility Platform) is an experimental implementation of the [IHE-RO SMRT integration profile](https://build.fhir.org/ig/IHE/RO.SMRT/branches/master/index.html). It enables early testing of SMRT workflows while the profile is under active development.

---

## 🌐 Project Overview

SMRTup is designed to provide a practical environment for experimenting with the SMRT workflow profile during its development phase. It acts as a utility platform where developers can prototype, test, and iterate on profile transactions.

---

## 🎯 Goals

- Provide a sandbox for testing SMRT-compliant interfaces
- Enable rapid prototyping and experimentation
- Support validation of interoperability workflows
- Serve as a foundation for future reference implementations

---

## ✨ Features

- Support for mock services and interface simulation
- Logging and traceability of test interactions
- Lightweight and developer-friendly setup

---

## 🚀 Usage

1. Clone the repository:

   ```bash
   git clone https://github.com/ulb-medinfo/SMRTup.git
   cd smrtup
   ```

2. Install dependencies:

   ```bash
   # Using Poetry (recommended)
   poetry install

   # Or using pip
   pip install .
   ```

3. Run the testbed:

   ```bash
   python main.py
   ```

4. Customize configuration in `config/` to define your test scenarios.

---

## 🔮 Future Direction

SMRTup is intended to evolve into a reference implementation of the SMRT interoperability standard. Planned enhancements include:

- Integration with real-world data sources
- Support for FHIR and other healthcare standards
- Advanced validation and conformance testing tools
- Web-based interface for scenario management

---

## 🤝 Contributing

Contributions are welcome! Please see the [CONTRIBUTING.md](https://github.com/ulb-medinfo/smrtup/blob/main/CONTRIBUTING.md) for guidelines.

---

## 📄 License

This project is licensed under the Apache License 2.0. See the [LICENSE](https://github.com/ulb-medinfo/smrtup/blob/main/LICENSE) file for details.
