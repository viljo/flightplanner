import pytest
from FlightPath.FlightRelation import FlightRelation
from FlightPath.FlightRelationManager import FlightRelationManager
from Units.Velocity import Velocity

SOME_ID = "some_id"


@pytest.fixture
def default_manager():
    return FlightRelationManager()


@pytest.fixture
def default_relation():
    data = {}
    data[FlightRelation.Type.BY_SPEED] = Velocity(-50)
    return FlightRelation(
        "id",
        data
    )


@pytest.fixture
def another_relation():
    data = {}
    data[FlightRelation.Type.BY_SPEED] = Velocity(50)
    return FlightRelation(
        "other_id",
        data
    )


@pytest.fixture
def none_relation():
    data = {}
    data[FlightRelation.Type.BY_SPEED] = Velocity(-50)
    return FlightRelation(
        FlightRelationManager.NO_RELATION,
        data
    )


def test_set_relation_to_empty_id_does_nothing(default_relation: FlightRelation):
    empty_manager = FlightRelationManager()
    empty_manager.add_relation("", default_relation)
    assert empty_manager[""] == None


def test_set_relation_relation_to_a_layer_id_sets_relation(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    assert default_manager.get_relation(
        default_relation.id) == default_relation


def test_set_valid_relation_to_none_clears_relation(default_manager: FlightRelationManager, default_relation: FlightRelation, none_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    default_manager.add_relation(SOME_ID, none_relation)
    assert default_manager.get_relation(default_relation.id) == None


def test_remove_relation_removes_relation(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    default_manager.remove_relation(SOME_ID)
    assert default_manager.get_relation(default_relation.id) == None


def test_manager_is_indexable(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    assert default_manager[default_relation.id] == default_relation
    assert default_manager[FlightRelationManager.NO_RELATION] == None


def test_manager_indexing_none_returns_none(default_manager: FlightRelationManager):
    assert default_manager[None] == None


def test_manager_get_parent_id_returns_none_if_no_parent(default_manager: FlightRelationManager):
    assert default_manager.get_parent(SOME_ID) == None


def test_manager_get_parent_id_returns_parent_id(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    assert default_manager.get_parent(
        default_relation.id) == SOME_ID


def test_manager_has_relation_returns_true_if_relation_exists(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    assert default_manager.has_relation(SOME_ID)


def test_manager_has_relation_returns_false_if_relation_does_not_exist(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    assert not default_manager.has_relation("not_a_relation")


def test_manager_add_relation_to_none_parent_does_nothing(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(
        FlightRelationManager.NO_RELATION, default_relation)
    assert default_manager.get_relation(SOME_ID) == None


def test_manager_add_multiple_relations_to_same_layer_behaves_like_set(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    new_relation = FlightRelation(
        "other_id",
        {
            FlightRelation.Type.BY_SPEED: Velocity(-50)
        }
    )
    default_manager.add_relation(SOME_ID, default_relation)
    default_manager.add_relation(SOME_ID, new_relation)
    assert default_manager.get_relation(
        default_relation.id) == default_relation
    assert default_manager.get_relation(new_relation.id) == new_relation


def test_json_serialization_works(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    assert default_manager.to_dict() == {
        "path_relations": [
            {
                "parent": SOME_ID,
                "relations": [default_relation.to_dict()]
            }
        ]
    }


def test_dict_deserialization_works(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    dict_data = default_manager.to_dict()
    new_manager = FlightRelationManager.from_dict(dict_data)
    assert new_manager.get_relation(default_relation.id) == default_relation


def test_dict_round_trip_works(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    dict_data = default_manager.to_dict()
    new_manager = FlightRelationManager.from_dict(dict_data)
    assert new_manager.get_relation(default_relation.id) == default_relation


def test_json_round_trip_works(default_manager: FlightRelationManager, default_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    json_data = default_manager.to_json()
    new_manager = FlightRelationManager.from_json(json_data)
    assert new_manager.get_relation(default_relation.id) == default_relation


def test_manager_remove_relation_removes_all_related_relations(default_manager: FlightRelationManager, default_relation: FlightRelation, another_relation: FlightRelation):
    default_manager.add_relation(SOME_ID, default_relation)
    default_manager.add_relation(SOME_ID, another_relation)
    default_manager.remove_relation(SOME_ID)
    assert default_manager.get_relation(default_relation.id) == None
    assert default_manager.get_relation(another_relation.id) == None
