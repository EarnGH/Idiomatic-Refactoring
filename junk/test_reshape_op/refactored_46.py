import unittest
import numpy as np
from op_test import OpTest

class TestReshapeOp(OpTest):
    def setUp(self):
        ori_shape = (2, 25)
        new_shape = (5, 10)

        self.op_type = "reshape"
        self.inputs = {"X": np.random.random(ori_shape).astype("float32")}
        self.attrs = {"shape": new_shape, "inplace": False}
        self.outputs = {"Out": self.inputs["X"].reshape(new_shape)}

    def test_check_output(self):
        self.check_output()

    def test_check_grad(self):
        self.check_grad(["X"], "Out")

class TestReshapeOpDimInfer(OpTest):
    def setUp(self, ori_shape, new_shape, infered_shape=None):
        self.op_type = "reshape"
        self.inputs = {"X": np.random.random(ori_shape).astype("float32")}
        self.attrs = {"shape": new_shape, "inplace": False}
        self.outputs = {"Out": self.inputs["X"].reshape(infered_shape or new_shape)}

    def test_check_output(self):
        self.check_output()

    def test_check_grad(self):
        self.check_grad(["X"], "Out")

class TestReshapeOpInplace(OpTest):
    def setUp(self, ori_shape, new_shape, infered_shape=None):
        self.op_type = "reshape"
        self.inputs = {"X": np.random.random(ori_shape).astype("float32")}
        self.attrs = {"shape": new_shape}
        self.outputs = {"Out": self.inputs["X"].reshape(infered_shape or new_shape)}

    def test_check_output(self):
        self.check_output()

    def test_check_grad(self):
        self.check_grad(["X"], "Out")

class TestReshapeOpWithInputShape(OpTest):
    def setUp(self):
        ori_shape = (6, 5)
        new_shape = (0, -1, 5)
        actual_shape = (2, 3, 5)

        self.op_type = "reshape"
        self.inputs = {
            "X": np.random.random(ori_shape).astype("float32"),
            "Shape": np.array(actual_shape, dtype="int32")
        }
        self.attrs = {"shape": new_shape}
        self.outputs = {"Out": self.inputs["X"].reshape(actual_shape)}

    def test_check_output(self):
        self.check_output()

    def test_check_grad(self):
        self.check_grad(["X"], "Out")

if __name__ == "__main__":
    unittest.main()
