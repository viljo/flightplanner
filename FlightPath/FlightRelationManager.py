
from FlightPath.FlightRelation import FlightRelation


class FlightRelationManager:
    """
    A class that manages the relationships between layers."
    """
    NO_RELATION = "None"

    def __init__(self):
        self.path_relations: dict[str, list[FlightRelation]] = {}

    def add_relation(self, parent_name: str, new_relation: FlightRelation):
        """Add a relation.

        Args:
            new_relation (str): The new relation to set as parent to the current layer.
            `FlightRelation.NO_RELATION` erases current relation.

        Note:
            No relation is added if current id is empty or NO_RELATION.
        """
        if parent_name == "":
            return
        if parent_name == self.NO_RELATION:
            return
        if new_relation.id == self.NO_RELATION:
            self.remove_relation(parent_name)
            return
        if parent_name not in self.path_relations:
            self.path_relations[parent_name] = [new_relation]
        elif new_relation in self.path_relations[parent_name]:
            # overwrite the relation
            self.path_relations[parent_name][self.path_relations[parent_name].index(
                new_relation)] = new_relation
        else:
            self.path_relations[parent_name].append(new_relation)

    def has_relation(self, relation: str) -> bool:
        """Check if the `relation` is parent to another layer

        Args:
            relation (str): The relation to check.
        Returns:
            bool: True if the relation is parent to another layer, False otherwise.
        """
        return relation in self.path_relations

    def has_parent(self, relation: str) -> bool:
        """Check if the `relation` has a parent.
        Returns:
            bool: True if the relation has a parent, False otherwise.
        """
        return self.get_parent(relation) is not None

    def get_parent(self, relation: str) -> str | None:
        """Get the parent that contain `relation`.

        Args:
            relation (str): The relation to check.
        Returns:
            Optional[str]: The parent that contain `relation`.
        """
        for p, relations, in self.path_relations.items():
            for r in relations:
                if r.id == relation:
                    return p
        return None

    def get_children(self, relation: str) -> list[FlightRelation]:
        """Get the children of the `relation`.
        Returns:
            list[str]: The children of the `relation`.
        """
        if relation not in self:
            return []
        return self.path_relations[relation]

    def get_relation(self, relation: str) -> FlightRelation | None:
        """Get the parent that contain `relation`.

        Args:
            relation (str): The relation to check.
        Returns:
            Optional[FlightRelation]: The parent that contain `relation`.
        """
        for p, relations in self.path_relations.items():
            for r in relations:
                if r.id == relation:
                    return r
        return None

    def remove_relation(self, relation: str):
        """Remove the relation from the current layer.
        Args:
            relation (str): The `relation` to remove.
        Note:
            Does nothing if the `relation` is not parent to another layer.
        """
        if relation in self:
            del self.path_relations[relation]

    def __getitem__(self, relation: str | None) -> FlightRelation | None:
        """Get the parent that contain `relation`.
        Args:
            relation (str): The relation to check.

        Returns:
            Optional[FlightRelation]: The parent that contain `relation`.
        """
        if relation is None:
            return None
        return self.get_relation(relation)

    def __contains__(self, relation: str) -> bool:
        """Check if the `relation` is parent to another layer
        """
        return self.has_relation(relation)
