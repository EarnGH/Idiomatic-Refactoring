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
        if bag_size and bag_size > 0:
            token, pos1, pos2, mask = self._reshape_inputs(token, pos1, pos2, mask)
        else:
            token, pos1, pos2, mask, scope = self._slice_inputs(scope, token, pos1, pos2, mask)

        rep = self._encode_sentences(token, pos1, pos2, mask, train, bag_size)

        bag_rep = self._average_bag_representation(rep, scope, bag_size)
        bag_rep = self.drop(bag_rep)
        bag_logits = self.fc(bag_rep)

        if not train:
            bag_logits = torch.softmax(bag_logits, dim=-1)

        return bag_logits

    def _reshape_inputs(self, token, pos1, pos2, mask):
        token = token.view(-1, token.size(-1))
        pos1 = pos1.view(-1, pos1.size(-1))
        pos2 = pos2.view(-1, pos2.size(-1))
        if mask is not None:
            mask = mask.view(-1, mask.size(-1))
        return token, pos1, pos2, mask

    def _slice_inputs(self, scope, token, pos1, pos2, mask):
        begin, end = scope[0][0], scope[-1][1]
        token = token[:, begin:end, :].view(-1, token.size(-1))
        pos1 = pos1[:, begin:end, :].view(-1, pos1.size(-1))
        pos2 = pos2[:, begin:end, :].view(-1, pos2.size(-1))
        if mask is not None:
            mask = mask[:, begin:end, :].view(-1, mask.size(-1))
        scope = scope - begin
        return token, pos1, pos2, mask, scope

    def _encode_sentences(self, token, pos1, pos2, mask, train, bag_size):
        if train or (bag_size and bag_size > 0):
            return self.sentence_encoder(token, pos1, pos2, mask) if mask is not None else self.sentence_encoder(token, pos1, pos2)
        else:
            return self._encode_in_batches(token, pos1, pos2, mask)

    def _encode_in_batches(self, token, pos1, pos2, mask):
        rep = []
        bs = 256
        total_bs = (len(token) + bs - 1) // bs
        for b in range(total_bs):
            with torch.no_grad():
                left = bs * b
                right = min(bs * (b + 1), len(token))
                if mask is not None:
                    rep.append(self.sentence_encoder(token[left:right], pos1[left:right], pos2[left:right], mask[left:right]).detach())
                else:
                    rep.append(self.sentence_encoder(token[left:right], pos1[left:right], pos2[left:right]).detach())
        return torch.cat(rep, 0)

    def _average_bag_representation(self, rep, scope, bag_size):
        if bag_size is None or bag_size == 0:
            return torch.stack([rep[start:end].mean(0) for start, end in scope], 0)
        else:
            batch_size = len(scope)
            rep = rep.view(batch_size, bag_size, -1)
            return rep.mean(1)
