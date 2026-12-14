from dataclasses import dataclass, field

from db import LocationEntity, session_factory, FINAL_DB, LocationAlias
from runatal_engine.models import RuneMatch
from runatal_engine.runatal import normalize
from skald_engine.skald import SkaldMatch, Prediction


@dataclass
class LocationNode:
    entity: LocationEntity
    runatal_evidence: list[RuneMatch] = field(default_factory=list)
    skald_evidence: list[SkaldMatch] = field(default_factory=list)
    resolution_methods: set[str] = field(default_factory=set)
    conflicts: list[SkaldMatch] = field(default_factory=list)

SessionLocal = session_factory(FINAL_DB)

class Midgard:

    def resolve(self, runes : list[RuneMatch], predictions):

        # Construct LocationNodes from runatal results.
        # Alias' map to their canonical entry
        nodes: dict[int, LocationNode] = {}

        with SessionLocal() as session:
            for match in runes:
                if match.rune.rune_type != "location":
                    continue
                rune = match.rune
                entity = session.get(LocationEntity, rune.id)
                node = nodes.setdefault(entity.location_id, LocationNode(entity=entity))
                node.runatal_evidence.append(match)
                node.resolution_methods.add("runatal_alias" if rune.is_alias else "runatal_canonical")

            for prd in predictions:
                if prd.prediction.entity_type != "location":
                    continue
                name = normalize(prd.prediction.name)

                matched_ids: set[int] = set()

                skald_entities = session.query(LocationEntity).filter(LocationEntity.normalized_canonical_name == name).all()
                for entity in skald_entities:
                    matched_ids.add(entity.location_id)

                skald_aliases = session.query(LocationAlias).filter(LocationAlias.normalized_alias == name).all()
                for alias in skald_aliases:
                    matched_ids.add(alias.location_id)

                # perhaps a way to track skald entity vs alias resolution
                for entity_id in matched_ids:
                    entity = session.get(LocationEntity, entity_id)
                    node = nodes.setdefault(entity_id, LocationNode(entity=entity))
                    node.skald_evidence.append(prd)
                    node.resolution_methods.add("skald")

                for start_id in list(nodes):
                    current_id = nodes[start_id].entity.parent_location_id
                    seen: set[int] = set()

                    while current_id is not None and current_id not in seen:
                        seen.add(current_id)

                        if current_id in nodes:
                            current = nodes[current_id]
                        else:
                            entity = session.get(LocationEntity, current_id)
                            if entity is None:
                                break
                            current = nodes.setdefault(current_id, LocationNode(entity=entity))
                            current.resolution_methods.add("Ancestor")
                        current_id = current.entity.parent_location_id
            for prd in predictions:
                if prd.prediction.entity_type != "person":
                    continue
                for node in nodes.values():
                    for match in node.runatal_evidence:
                        if match.start < prd.stop and prd.start < match.stop:
                            node.conflicts.append(prd)




            return nodes
                # normalize?
                # search entity table for name
                # if no entity
                    # search alias table for names
                    # if no entity
                        # fuzzy search canonical for names
                            # if no entity
                            # fuzzy search for alias for names





        #first
        #resolve all runatal runes to location nodes
        # for match in matches
        # if is_alias
        # if hard
        # should be 1 to 1 fk lookup
        # is contextual
        # will be 1 * fk lookup - nodes for each
        #  db.get(match.entity_id)
        #   node.create(match)

        # for predictions in prediction
        # if name matches name in nodes
        # add to this node
        # db entity exact normalized lookup
        # db entity fuzzy lookup
        # db alias exact lookup
        # db alias fuzzy lookup

        # each result from that is mapped to a node.

        # collapse
        # if node.id == node.id
        # combine nodes and evidence lists.

        # for node in now unique set of nodes with rolled up evidence
        # follow the node's parent id up the tree from the db
        # construct a node at each point

        # return, set of location node chains

        # build nodes
        # for location in skald predictions
        # if db.get location = 1
        # create location node
        # else - record prediction missing from dataset

        # for location in runatal predictions
        # if db.get location = 1
        # create location node
        # else - error

        # Collapse duplicates
        # For node in nodes,
        # if node in set(nodes)
        # set(node).count++
        # set(node).runatal / skald_evidence.append(node)

        # for node in nodes
        # create node from parent id
        # continue until all chains built


        # iterate chains starting at deepest node
        # runatal direct mention?
        # Skald direct mention?
        # skald and runatal agree?
        # Multiple mentions?
        # if node not leaf
        # count number of leaf nodes with this node as its parent
        # assign score

        # Prob do a second pass later in pipeline - 1st run baseline, second run uses other category baselines to enrich understanding


        # collapse overlaps

        #










        """
        get all runatal locations
        get all skald locations
        resolve skald locations against db
        -> resolve | unresolve
 
        SO THE NEXT MAJOR TASK IS HOW I HANDLE SKALD RESOLUTION
        - Has to be hard with manual curation for no hits
 
        RuneMatches:
        - {RuneMatch}
 
        For candidate in candidates -> One Predicition
 
        # Thnk a score needs to come in here - based on occurance in doc + TF-IDF baesd on occurance of the keyword in corpus
        Then we can map runematches nad predictions to one identical type.
        RuneMatches:
        - Name
        - Type
        - Start
        - Stop
 
        Predictions:
        [ {
        type:
        name:
        score:
        start:
        stop:
        }]
 
        Actually propbably better itterating each rune first one at a time asking is this true?
        count occurances, more == more confident
        does it overlap?
        no -> continue
        yes -> Does skald agree on name?
        No -> CONFLICT -> Need to be bucketed to see after other proof
        yes -> On type>
        No -> Same conflict bucking
        Yes -> more confidence.
 
        For conflict resolution - handle it  per type. maybe parse per type?
 
        Like for a location, we would want to see if any other locations in the matches
        belong to its chain.
 
        1. Check overlaps.
        1.1 If overlap, do we agree on name?
        1.1.1 If yes -> do we agree on type>
        1.1.2 If yes -> this is correct
        1.1.3 If no -> compare types w/ rules ie. Person > location. Apply score -> Make a decision
        """
