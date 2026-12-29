"""Small, conventional node fixtures used to execute actual linked-list/tree code."""
class ListNode:
    registry=[]
    def __init__(self,val=0,next=None,random=None):
        self.val=val
        self.next=next
        self.random=random
        self.prev=None
        self.uid='n'+str(len(ListNode.registry))
        ListNode.registry.append(self)
    def __repr__(self):return self.uid

Node=ListNode
LINK_IDS={206,141,19,138,23,25,146,21,2,160,234,142,24,61,92,143,148,147,86,82,83,203,237,445,328,725,430,1171,876,82,83,1019}
LIST_RETURN_IDS={206,19,23,25,21,2,24,61,92,143,148,147,86,82,83,203,445,328,1171}
def chain(values):
    nodes=[ListNode(v) for v in values]
    for a,b in zip(nodes,nodes[1:]):a.next=b
    return nodes[0] if nodes else None,nodes
def prepare(id,args):
    ListNode.registry.clear()
    args=dict(args)
    if id==138:
        pairs=args['head'];nodes=[ListNode(v) for v,_ in pairs]
        for i,node in enumerate(nodes):
            node.next=nodes[i+1] if i+1<len(nodes) else None
            node.random=nodes[pairs[i][1]] if pairs[i][1] is not None else None
        args['head']=nodes[0] if nodes else None
    elif id in (141,142):
        head,nodes=chain(args['head']);pos=args.pop('pos')
        if nodes and pos>=0:nodes[-1].next=nodes[pos]
        args['head']=head
    elif id==237:
        head,nodes=chain(args["head"])
        args={"node":nodes[args["index"]]}
    elif id==160:
        common,shared=chain(args.pop('common'))
        a,an=chain(args.pop('prefixA'));b,bn=chain(args.pop('prefixB'))
        if an:an[-1].next=common
        if bn:bn[-1].next=common
        args={'headA':a or common,'headB':b or common}
    else:
        for k,v in list(args.items()):
            if k in ('head','l1','l2','list1','list2','headA','headB') and isinstance(v,list):args[k]=chain(v)[0]
            elif k=='lists':args[k]=[chain(x)[0] for x in v]
    return args
def graph():
    return [{'id':node.uid,'value':node.val,'next':node.next.uid if node.next else None,
             'random':node.random.uid if node.random else None,'prev':node.prev.uid if node.prev else None,
             **({'key':node.key} if hasattr(node,'key') else {})} for node in ListNode.registry]
def serialize_list(node):
    values=[];seen=set()
    while node:
        assert node.uid not in seen,"Cycle in returned noncyclic list"
        seen.add(node.uid);values.append(node.val);node=node.next
    return values
def serialize_random(node,original_count):
    values=[];nodes=[]
    while node:
        assert node not in nodes,"Unexpected cycle in clone"
        assert int(node.uid[1:])>=original_count,"Clone reuses original node"
        nodes.append(node);node=node.next
    for node in nodes:
        values.append([node.val,nodes.index(node.random) if node.random else None])
    return values
