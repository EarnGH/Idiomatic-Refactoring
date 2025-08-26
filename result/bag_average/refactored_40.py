import torch
from torch import nn
from .base_model import BagRE

class BagAverage(BagRE):
    """
    Average policy for bag-level relation extraction.
    """

    def __init__(self, sentence_encoder, num_class, rel2id):
        """
        Args:
            sentence_encoder: encoder for sentences
            num_class: number of classes
            rel2id: dictionary of relation name -> id mapping
        """
        super().__init__()
        self.sentence_encoder = sentence_encoder
        self.num_class = num_class
        self.fc = nn.Linear(self.sentence_encoder.hidden_size, num_class)
        self.softmax = nn.Softmax(dim=-1)
        self.rel2id = rel2id
        self.id2rel = {id: rel for rel, id in rel2id.items()}
        self.drop = nn.Dropout()

    def infer(self, bag):
        """
        Args:
            bag: bag of sentences with the same entity pair
                [{
                  'text' or 'token': ..., 
                  'h': {'pos': [start, end], ...}, 
                  't': {'pos': [start, end], ...}
                }]
        Return:
            (relation, score)
        """
        # Placeholder for the actual implementation
        pass

    def forward(self, label, scope, token, pos1, pos2, mask=None, train=True, bag_size=None):
        """
        Args:
            label: (B), label of the bag
            scope: (B), scope for each bag
            token: (nsum, L), index of tokens
            pos1: (nsum, L), relative position to head entity
            pos2: (nsum, L), relative position to tail entity
            mask: (nsum, L), used for piece-wise CNN
        Return:
            logits, (B, N)
        """
        if bag_size:
            token, pos1, pos2 = (x.view(-1, x.size(-1)) for x in (token, pos1, pos2))
            if mask is not None:
                mask = mask.view(-1, mask.size(-1))
        else:
            begin, end = scope[0][0], scope[-1][1]
            token, pos1, pos2 = (x[:, begin:end, :].view(-1, x.size(-1)) for x in (token, pos1, pos2))
            if mask is not None:
                mask = mask[:, begin:end, :].view(-1, mask.size(-1))
            scope -= begin

        if train or bag_size:
            rep = self.sentence_encoder(token, pos1, pos2, mask) if mask is not None else self.sentence_encoder(token, pos1, pos2)
        else:
            rep = []
            bs = 256
            for b in range(0, len(token), bs):
                with torch.no_grad():
                    slice_ = slice(b, min(b + bs, len(token)))
                    rep.append(self.sentence_encoder(token[slice_], pos1[slice_], pos2[slice_], mask[slice_]).detach() if mask is not None else self.sentence_encoder(token[slice_], pos1[slice_], pos2[slice_]).detach())
            rep = torch.cat(rep, 0)

        # Average
        if bag_size is None or bag_size == 0:
            bag_rep = torch.stack([rep[start:end].mean(0) for start, end in scope], 0)
        else:
            rep = rep.view(len(scope), bag_size, -1)
            bag_rep = rep.mean(1)

        bag_rep = self.drop(bag_rep)
        bag_logits = self.fc(bag_rep)

        if not train:
            bag_logits = torch.softmax(bag_logits, dim=-1)

        return bag_logits
