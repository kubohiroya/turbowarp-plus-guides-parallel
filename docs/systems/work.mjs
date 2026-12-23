export function sum(begin,end){
  let result=0;
  for(let i=begin;i<end;i++)result+=i%97;
  return result;
}
