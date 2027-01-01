# Medical Device Software Intern | Glucose Alarm Pipeline in Python: Filter, Dropout Guard, Deadline Alarm and an IEC 62304-Style Trace Table

A practice project built from four postings for software people on regulated medical devices. Insulet's Co-op, Embedded Software Test Engineering asks for software requirement analysis and test cases for embedded software. Abbott's Software Engineer II, Cardiac Rhythm Management writes and maintains requirement and interface specifications and the test procedures that check them. Johnson & Johnson MedTech's Heart Recovery Software R&D Co-Op (Abiomed) helps build embedded software for a class II medical device and maintains its software requirements. Neuralink's Software Engineer Intern, Implant maintains design control verification testing software and prefers safety-critical experience. You build a glucose alarm pipeline in plain Python on synthetic data. A simulated sensor adds noise, spikes, dropouts and frozen readings. You write requirements as sentences a test can fail, filter the stream, raise a low alarm inside a deadline, guard against dropouts, give a dead sensor its own alert, score missed and false alarms over thousands of runs, then generate a requirements-to-tests trace table in the IEC 62304 style and add a build gate that fails when the table has a hole. This is not a medical device and not clinical guidance. The data is synthetic and every threshold is a placeholder.

Built step-by-step with [KhwajaLabs Build](https://khwajalabs.com).

## Stack
- Python
- unittest
- Requirements
- Traceability
- IEC 62304
- Signal filtering
