from editor.base_node import BaseNode

from .values import BooleanValueNode
from .values import IntegerValueNode
from .values import FloatValueNode
from .values import ColorValueNode
from .values import VariableReferenceValueNode
from .values import Vector2dValueNode
from .values import Vector3dValueNode
from .values import EventValueNode
from .constants import PiConstantNode
from .constants import EConstantNode
from .constants import InfinityConstantNode
from .trigonometric import SineNode
from .trigonometric import CosineNode
from .trigonometric import TangentNode
from .trigonometric import ArcsineNode
from .trigonometric import ArccosineNode
from .trigonometric import ArctangentNode
from .logic import NegateNode
from .logic import CompareGreaterThanNode
from .logic import CompareLessThanNode
from .logic import CompareEqualNode
from .logic import ChoiceNode
from .logic import CompareGreaterEqualNode
from .logic import CompareLessEqualNode
from .rounding import RoundNode
from .rounding import FloorNode
from .rounding import CeilNode
from .colors import CombineRgbNode
from .colors import SplitRgbNode
from .colors import CombineHsvNode
from .colors import SplitHsvNode
from .colors import MixColorsNode
from .viewers import NumberViewerNode
from .viewers import ColorViewerNode
from .viewers import TypeViewerNode
from .vectors import CombineVector2dNode
from .vectors import CombineVector3dNode
from .vectors import SplitVector2dNode
from .vectors import SplitVector3dNode
from .groups import GroupInstanceNode
from .groups import GroupInputNode
from .groups import GroupOutputNode
from .arithmetic import AddNode
from .arithmetic import SubtractNode
from .arithmetic import MultiplyNode
from .arithmetic import DivideNode
from .arithmetic import ModuloNode
from .variables import InputNode
from .variables import OutputNode
from .variables import IndexedInputNode
from .variables import IndexedOutputNode
from .variables import VariableLengthNode
from .iteration import AscendingIntegersNode
from .iteration import RandomNode
from .iteration import RandomPermutationNode
from .iteration import ConcatenateNode
from .iteration import ReverseNode
from .iteration import ArrayAccessNode
from .iteration import ArrayReplaceNode
from .time_aware_nodes import IntegrateNode
from .time_aware_nodes import TappedTimerNode
from .time_aware_nodes import SlopeLimiterNode
from .time_aware_nodes import DifferentiateNode
from .coordinates import RadToDegNode
from .coordinates import DegToRadNode
from .coordinates import CartesianToPolarNode
from .coordinates import PolarToCartesianNode
from .analytic import PowerNode
from .analytic import ExpNode
from .analytic import LogarithmNode
from .analytic import NaturalLogarithmNode
from .analytic import Log1pNode
from .other import ShortToBytesNode
from .other import MinNode
from .other import MaxNode
from .other import AbsNode
from .events import EventCounterNode
from .events import TriggerNode
from .primitives import TimeNode
from .primitives import TicknumberNode
from .primitives import StorageNode
from .primitives import EventToIntNode
from .primitives import EventToBoolNode
from .primitives import IntToEventNode
from .primitives import GlobalResetEventNode

all_nodes = [
    AddNode,
    SubtractNode,
    MultiplyNode,
    DivideNode,
    SineNode,
    CosineNode,
    TangentNode,
    ArcsineNode,
    ArccosineNode,
    ArctangentNode,
    RadToDegNode,
    DegToRadNode,
    CartesianToPolarNode,
    PolarToCartesianNode,
    ShortToBytesNode,
    ModuloNode,
    InputNode,
    IntegrateNode,
    OutputNode,
    NumberViewerNode,
    ColorViewerNode,
    CombineRgbNode,
    SplitRgbNode,
    CombineHsvNode,
    SplitHsvNode,
    NegateNode,
    CompareGreaterThanNode,
    CompareLessThanNode,
    CompareEqualNode,
    MinNode,
    MaxNode,
    RoundNode, 
    FloorNode,
    CeilNode,
    ChoiceNode,
    AscendingIntegersNode,
    IndexedInputNode,
    IndexedOutputNode,
    VariableLengthNode,
    BooleanValueNode,
    IntegerValueNode,
    FloatValueNode,
    ColorValueNode,
    TypeViewerNode,
    VariableReferenceValueNode,
    PiConstantNode,
    EConstantNode,
    PowerNode,
    ExpNode,
    LogarithmNode,
    NaturalLogarithmNode,
    Log1pNode,
    EventCounterNode,
    EventValueNode,
    MixColorsNode,
    TappedTimerNode,
    GroupInstanceNode,
    GroupInputNode,
    GroupOutputNode,
    ConcatenateNode,
    SlopeLimiterNode,
    DifferentiateNode,
    TriggerNode,
    RandomNode,
    RandomPermutationNode,
    AbsNode,
    TimeNode,
    TicknumberNode,
    StorageNode,
    ReverseNode,
    CombineVector2dNode,
    CombineVector3dNode,
    SplitVector2dNode,
    SplitVector3dNode,
    Vector2dValueNode,
    Vector3dValueNode,
    EventToIntNode,
    EventToBoolNode,
    IntToEventNode,
    GlobalResetEventNode,
    ArrayAccessNode,
    ArrayReplaceNode,
    InfinityConstantNode,
    CompareGreaterEqualNode,
    CompareLessEqualNode
]

all_node_classes_by_id = {}
for nt in all_nodes:
    all_node_classes_by_id.update({nt.node_class_id: nt})
BaseNode.all_node_classes_by_id = all_node_classes_by_id

if len(all_node_classes_by_id) != len(all_nodes):
    print(len(all_node_classes_by_id))
    print(len(all_nodes))
    assert False


categories = [
    ("Variables", [
        InputNode,
        OutputNode,
        IndexedInputNode,
        IndexedOutputNode,
        VariableLengthNode
    ]),
    ("Values", [
        BooleanValueNode,
        IntegerValueNode,
        FloatValueNode,
        ColorValueNode,
        Vector2dValueNode,
        Vector3dValueNode,
        VariableReferenceValueNode,
        EventValueNode
    ]),
    ("Math", [
        ("Arithmetic", [
            AddNode,
            SubtractNode,
            MultiplyNode,
            DivideNode,
            ModuloNode
        ]),
        ("Trigonometric", [
            SineNode,
            CosineNode,
            TangentNode,
            ArcsineNode,
            ArccosineNode,
            ArctangentNode
        ]),
        ("Logarithmic / Exponential", [
            PowerNode,
            ExpNode,
            LogarithmNode,
            NaturalLogarithmNode,
            Log1pNode
        ]),
        ("Comparison", [
            CompareLessThanNode,
            CompareLessEqualNode,
            CompareEqualNode,
            CompareGreaterEqualNode,
            CompareGreaterThanNode
        ]),
        ("Rounding", [
            RoundNode, 
            FloorNode,
            CeilNode
        ]),
        ("Coordinates", [
            CartesianToPolarNode,
            PolarToCartesianNode
        ]),
        ("Constants", [
            PiConstantNode,
            EConstantNode,
            InfinityConstantNode
        ]),
        ("Other", [
            NegateNode,
            ShortToBytesNode,
            MinNode,
            MaxNode,
            AbsNode,
            ChoiceNode
        ])
    ]),
    ("Colors", [
        CombineRgbNode,
        SplitRgbNode,
        CombineHsvNode,
        SplitHsvNode
    ]),
    ("Vectors", [
        CombineVector2dNode,
        CombineVector3dNode,
        SplitVector2dNode,
        SplitVector3dNode
    ]),
    ("Arrays", [
        AscendingIntegersNode,
        RandomNode,
        RandomPermutationNode,
        ConcatenateNode,
        ReverseNode,
        ArrayAccessNode,
        ArrayReplaceNode
        # element insert node
        # array_length_node
        # repeat node
    ]),
    ("Events and Time", [
        EventToIntNode,
        EventToBoolNode,
        IntToEventNode,
        StorageNode,
        TimeNode,
        TicknumberNode,
        GlobalResetEventNode
    ]),
    ("Deprecated", [
        IntegrateNode,
        DifferentiateNode,
        SlopeLimiterNode,
        MixColorsNode,
        RadToDegNode,
        DegToRadNode,
        EventCounterNode,
        TappedTimerNode,
        TriggerNode
    ]),
    ("Viewers", [
        NumberViewerNode,
        ColorViewerNode,
        TypeViewerNode
    ]),
    ("Group", [
        GroupInputNode,
        GroupOutputNode
    ]),
]