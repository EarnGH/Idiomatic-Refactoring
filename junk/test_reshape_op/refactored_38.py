import unittest
import numpy as np
from op_test import OpTest


class BaseTestReshapeOp(OpTest):
    def setUp(self, ori_shape, new_shape, infered_shape=None, inplace=False):
        self.op_type = "reshape"
        self.inputs = {"X": np.random.random(ori_shape).astype("float32")}
        self.attrs = {"shape": new_shape, "inplace": inplace}
        target_shape = infered_shape if infered_shape else new_shape
        self.outputs = {"Out": self.inputs["X"].reshape(target_shape)}

    def test_check_output(self):
        self.check_output()

    def test_check_grad(self):
        self.check_grad(["X"], "Out")


class TestReshapeOp(BaseTestReshapeOp):
    def setUp(self):
        super().setUp(ori_shape=(2, 25), new_shape=(5, 10))


class TestReshapeOpDimInfer1(BaseTestReshapeOp):
    def setUp(self):
        super().setUp(ori_shape=(5, 10), new_shape=(5, -1, 5))


class TestReshapeOpDimInfer2(BaseTestReshapeOp):
    def setUp(self):
        super().setUp(ori_shape=(2, 2, 6), new_shape=(2, 0, 3, -1), infered_shape=(2, 2, 3, -1))


class TestReshapeOpInplace(BaseTestReshapeOp):
    def setUp(self):
        super().setUp(ori_shape=(2, 25), new_shape=(5, 10), inplace=True)


class TestReshapeOpDimInferInplace1(BaseTestReshapeOp):
    def setUp(self):
        super().setUp(ori_shape=(5, 10), new_shape=(5, -1, 5), inplace=True)


class TestReshapeOpDimInferInplace2(BaseTestReshapeOp):
    def setUp(self):
        super().setUp(ori_shape=(2, 2, 6), new_shape=(2, 0, 3, -1), infered_shape=(2, 2, 3, -1), inplace=True)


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
