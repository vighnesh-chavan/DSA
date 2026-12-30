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

class TreeNode:
    registry=[]
    def __init__(self,val=0,left=None,right=None):
        self.val,self.left,self.right=val,left,right
        self.next=None
        self.uid="t"+str(len(TreeNode.registry))
        TreeNode.registry.append(self)
    def __repr__(self):return self.uid

TREE_IDS={104,543,103,105,199,230,236,98,124,100,101,110,111,112,144,145,94,102,108,226,235,572,617,257,404,501,530,637,700,701,450,113,116,117,129,173,199,222}
TREE_IDS.update({437,337,116,129,114,297,653,449,515,538,783,513,669})
TREE_RETURN_IDS={449,538,700,105,108,226,617,701,450,106,114,297,654,889,1008,1379,701,450,669}
def tree(values):
    from collections import deque
    if not values or values[0] is None:return None
    root=TreeNode(values[0]);queue=deque([root]);index=1
    while queue and index<len(values):
        parent=queue.popleft()
        for field in ('left','right'):
            if index<len(values):
                val=values[index];index+=1
                if val is not None:
                    child=TreeNode(val);setattr(parent,field,child);queue.append(child)
    return root
def prepare_tree(id,args):
    TreeNode.registry.clear()
    args=dict(args)
    for k in ('root','p','q','root1','root2','subRoot'):
        if k in args and isinstance(args[k],list):args[k]=tree(args[k])
    if id in (236,235):
        for k in ('p','q'):args[k]=next(n for n in TreeNode.registry if n.val==args[k])
    return args
def tree_graph():
    return [{'id':n.uid,'value':n.val,'left':n.left.uid if n.left else None,'right':n.right.uid if n.right else None,'next':n.next.uid if n.next else None} for n in TreeNode.registry]
def serialize_tree(root):
    from collections import deque
    if not root:return []
    q=deque([root]);out=[];seen=set()
    while q:
        n=q.popleft()
        if n:
            assert n not in seen
            seen.add(n);out.append(n.val);q.extend((n.left,n.right))
        else:out.append(None)
    while out and out[-1] is None:out.pop()
    return out

class GraphNode:
    registry=[]
    def __init__(self,val=0,neighbors=None):
        self.val=val;self.neighbors=neighbors or []
        self.uid="g"+str(len(GraphNode.registry));GraphNode.registry.append(self)
    def __repr__(self):return self.uid
def prepare_graph(args):
    GraphNode.registry.clear()
    adj=args['adjList'];nodes=[GraphNode(i+1) for i in range(len(adj))]
    for i,row in enumerate(adj):nodes[i].neighbors=[nodes[j-1] for j in row]
    return {'node':nodes[0] if nodes else None}
def graph_nodes():
    return [{'id':node.uid,'value':node.val,'neighbors':[x.uid for x in node.neighbors]} for node in GraphNode.registry]
def serialize_graph(node,original_count):
    if not node:return []
    seen=set();todo=[node];rows={}
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);assert int(n.uid[1:])>=original_count
        rows[n.val]=[x.val for x in n.neighbors];todo.extend(n.neighbors)
    return [rows[k] for k in sorted(rows)]
